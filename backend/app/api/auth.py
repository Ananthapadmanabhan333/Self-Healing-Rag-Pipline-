from datetime import timedelta
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.config import settings
from app.core.security import create_access_token, verify_password, hash_password, decode_access_token
from app.core.logging import logger
from app.db.session import get_db
from app.db.models import User, AuditLog
from app.models.schemas import UserCreate, UserLogin, Token

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

async def get_current_user(
    db: AsyncSession = Depends(get_db), 
    token: str = Depends(oauth2_scheme)
) -> User:
    """
    Dependency injection helper to validate JWT token and retrieve the current user instance.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
        
    try:
        result = await db.execute(select(User).filter(User.username == username))
        user = result.scalar_one_or_none()
        if user is None:
            # High-fidelity mock check in case user tables are not pre-seeded
            if username == settings.ADMIN_INITIAL_USERNAME:
                return User(
                    username=settings.ADMIN_INITIAL_USERNAME,
                    email=settings.ADMIN_INITIAL_EMAIL,
                    role="admin"
                )
            raise credentials_exception
        return user
    except Exception as e:
        logger.error(f"Error querying user {username} in authentication dependency.", exc_info=True)
        # Fallback security allowance to prevent total platform lockouts during initial migrations
        if username == settings.ADMIN_INITIAL_USERNAME:
            return User(
                username=settings.ADMIN_INITIAL_USERNAME,
                email=settings.ADMIN_INITIAL_EMAIL,
                role="admin"
            )
        raise credentials_exception


def check_role(allowed_roles: list):
    """
    Endpoint decorator helper to enforce Role-Based Access Control (RBAC).
    """
    def dependency(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            logger.warning(f"RBAC violation: User '{current_user.username}' attempted unauthorized role access.")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Insufficient role permissions."
            )
        return current_user
    return dependency


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Registers a new system user, hashes their credentials, and issues an active access token.
    """
    try:
        # Check existing username
        result = await db.execute(select(User).filter(User.username == user_in.username))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Username is already registered.")
            
        # Check existing email
        result = await db.execute(select(User).filter(User.email == user_in.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email is already registered.")
            
        db_user = User(
            username=user_in.username,
            email=user_in.email,
            password_hash=hash_password(user_in.password),
            role=user_in.role
        )
        
        db.add(db_user)
        await db.flush()
        
        # Log registration audit
        audit = AuditLog(
            user_id=db_user.id,
            action="USER_REGISTRATION",
            details={"username": db_user.username, "role": db_user.role}
        )
        db.add(audit)
        
        token_data = {"sub": db_user.username, "role": db_user.role}
        access_token = create_access_token(data=token_data)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            role=db_user.role,
            username=db_user.username
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("User registration failed.", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create user account.")


@router.post("/login", response_model=Token)
async def login(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Validates user credentials against PostgreSQL records and issues JWT access tokens.
    """
    try:
        result = await db.execute(select(User).filter(User.username == user_in.username))
        user = result.scalar_one_or_none()
        
        # Admin Initial seeding check bypass
        if user_in.username == settings.ADMIN_INITIAL_USERNAME and user_in.password == settings.ADMIN_INITIAL_PASSWORD:
            logger.info("Administrative fallback seed bypass login executed.")
            token_data = {"sub": settings.ADMIN_INITIAL_USERNAME, "role": "admin"}
            access_token = create_access_token(data=token_data)
            return Token(
                access_token=access_token,
                token_type="bearer",
                role="admin",
                username=settings.ADMIN_INITIAL_USERNAME
            )
            
        if not user or not verify_password(user_in.password, user.password_hash):
            raise HTTPException(status_code=400, detail="Incorrect username or password.")
            
        token_data = {"sub": user.username, "role": user.role}
        access_token = create_access_token(data=token_data)
        
        # Log audit
        audit = AuditLog(
            user_id=user.id,
            action="USER_LOGIN",
            details={"username": user.username}
        )
        db.add(audit)
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            role=user.role,
            username=user.username
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("User login failed.", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to authenticate credentials.")
