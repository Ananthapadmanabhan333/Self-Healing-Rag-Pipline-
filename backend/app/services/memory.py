from typing import Any, Dict, List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import ChatMessage, ChatSession
from app.db.qdrant import qdrant_service
from app.db.redis import redis_service
from app.core.logging import logger

class MemoryService:
    @staticmethod
    async def get_recent_messages(
        db: AsyncSession, 
        session_id: str, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieves the most recent messages for a conversation session from PostgreSQL.
        """
        try:
            result = await db.execute(
                select(ChatMessage)
                .filter(ChatMessage.session_id == session_id)
                .order_by(desc(ChatMessage.created_at))
                .limit(limit)
            )
            messages = result.scalars().all()
            
            # Return in chronological order
            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "citations": msg.citations,
                    "created_at": msg.created_at.isoformat() if msg.created_at else None
                }
                for msg in reversed(messages)
            ]
        except Exception as e:
            logger.error(f"Error fetching memory history for session: {session_id}", exc_info=True)
            return []

    @staticmethod
    async def store_message(
        db: AsyncSession,
        session_id: str,
        role: str,
        content: str,
        citations: Optional[List[Dict[str, Any]]] = None,
        traces: Optional[Dict[str, Any]] = None,
        metrics: Optional[Dict[str, Any]] = None
    ) -> Optional[ChatMessage]:
        """
        Persists a single message in the chat history database.
        """
        try:
            message = ChatMessage(
                session_id=session_id,
                role=role,
                content=content,
                citations=citations or [],
                agent_traces=traces or {},
                metrics=metrics or {}
            )
            db.add(message)
            await db.flush()
            return message
        except Exception as e:
            logger.error("Failed to commit chat message to historical database.", exc_info=True)
            return None

    @staticmethod
    def get_user_profile(user_id: str) -> Dict[str, Any]:
        """
        Loads the cached user preference profile from Redis.
        """
        profile_key = f"user_profile:{user_id}"
        cached = redis_service.get(profile_key)
        if cached:
            try:
                import json
                return json.loads(cached)
            except Exception:
                pass
        return {"preferences": {}, "last_active": None}

    @staticmethod
    def save_user_profile(user_id: str, profile_data: Dict[str, Any]) -> bool:
        """
        Persists key user traits, interests or preferences in Redis.
        """
        profile_key = f"user_profile:{user_id}"
        try:
            import json
            serialized = json.dumps(profile_data)
            return redis_service.set(profile_key, serialized, ttl=3600 * 24 * 30)  # 30 days
        except Exception as e:
            logger.error(f"Failed to cache user profile in Redis for user: {user_id}", exc_info=True)
            return False


# Global Memory Service Singleton
memory_service = MemoryService()
