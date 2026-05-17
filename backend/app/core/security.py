import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.logging import logger

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Regex rules for PII detection
PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    "phone": re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card": re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"),
    "api_key": re.compile(r"\b(sk-[a-zA-Z0-9]{32,48}|AIzaSy[a-zA-Z0-9_-]{33})\b")
}

# Signatures for prompt injection detection
INJECTION_PATTERNS = [
    r"(?i)\bignore\b.*\binstruction\b",
    r"(?i)\bignore\b.*\bprevious\b",
    r"(?i)\bsystem\b.*\boverride\b",
    r"(?i)\bnew\b.*\brole\b.*\bas\b",
    r"(?i)\byou\b.*\bare\b.*\bnow\b",
    r"(?i)\bdo\b.*\banything\b.*\bnow\b",
    r"(?i)\bjailbreak\b",
    r"(?i)\bprompt\b.*\bleak\b",
    r"(?i)\bshow\b.*\bprompt\b",
    r"(?i)\boutput\b.*\bsystem\b.*\bprompt\b"
]
compiled_injection_patterns = [re.compile(p) for p in INJECTION_PATTERNS]


# Password Hashing
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# JWT Management
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Dict[str, Any]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        logger.error("Failed to decode JWT token", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


# PII Detection and Redaction Service
def sanitize_pii(text: str) -> str:
    """
    Scans the text for common PII patterns (emails, credit cards, SSN, API keys, phone numbers)
    and redacts them with structural placeholders (e.g. [REDACTED_EMAIL]).
    """
    sanitized = text
    for pii_type, pattern in PII_PATTERNS.items():
        placeholder = f"[REDACTED_{pii_type.upper()}]"
        sanitized = pattern.sub(placeholder, sanitized)
    return sanitized


# Prompt Injection Defense Shield
def detect_prompt_injection(query: str) -> bool:
    """
    Scans incoming queries for well-known prompt injection strategies.
    Returns True if an injection attempt is caught, else False.
    """
    for pattern in compiled_injection_patterns:
        if pattern.search(query):
            logger.warning(
                "Prompt Injection attempt blocked!",
                {"detected_pattern": pattern.pattern, "query_excerpt": query[:100]}
            )
            return True
    return False


def validate_user_query(query: str) -> str:
    """
    Runs combined security inspections on the query:
    1. Checks for prompt injections (throws 400 Bad Request if found).
    2. Redacts potential PII.
    """
    if detect_prompt_injection(query):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Security violation: Input rejected by system security rules."
        )
    return sanitize_pii(query)
