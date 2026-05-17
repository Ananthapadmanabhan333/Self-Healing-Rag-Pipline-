from fastapi import APIRouter, Depends, HTTPException, status
from app.api.auth import get_current_user, check_role
from app.core.config import settings
from app.core.logging import logger
from typing import Any, Dict

router = APIRouter(prefix="/agents", tags=["Agent Diagnostics"])

@router.get("/status")
def get_agents_status(
    current_user: Any = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Exposes diagnostics status, active model definitions, and validation constraints for the multi-agent graph.
    """
    return {
        "status": "ONLINE",
        "orchestrator": "LangGraph State Machine",
        "agents": {
            "query_rewriter": {"status": "ACTIVE", "model": settings.PRIMARY_LLM_MODEL, "provider": settings.DEFAULT_LLM_PROVIDER},
            "retrieval": {"status": "ACTIVE", "vector_db": "Qdrant", "similarity": "Cosine"},
            "reranker": {"status": "ACTIVE", "model": settings.RERANKER_MODEL},
            "generator": {"status": "ACTIVE", "model": settings.PRIMARY_LLM_MODEL, "streaming": True},
            "critic": {"status": "ACTIVE", "model": settings.CRITIC_LLM_MODEL},
            "reflection": {"status": "ACTIVE", "reasoning": "Sub-optimal parameters root-cause analysis"},
            "final_response": {"status": "ACTIVE", "guardrails": "Hallucination refusal triggers"}
        },
        "thresholds": {
            "min_confidence_score": settings.MIN_CONFIDENCE_SCORE,
            "max_hallucination_score": settings.MAX_HALLUCINATION_SCORE,
            "min_groundedness_score": settings.MIN_GROUNDEDNESS_SCORE,
            "min_source_alignment": settings.MIN_SOURCE_ALIGNMENT,
            "max_self_healing_retries": settings.MAX_RETRIES
        }
    }


@router.post("/configure", dependencies=[Depends(check_role(["admin"]))])
def update_agent_thresholds(
    config_update: Dict[str, Any],
    current_user: Any = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Allows system administrators to override default quality constraints in real-time.
    """
    logger.warning(f"Admin '{current_user.username}' is updating agent validation parameters.")
    
    if "min_confidence_score" in config_update:
        settings.MIN_CONFIDENCE_SCORE = float(config_update["min_confidence_score"])
    if "max_hallucination_score" in config_update:
        settings.MAX_HALLUCINATION_SCORE = float(config_update["max_hallucination_score"])
    if "max_retries" in config_update:
        settings.MAX_RETRIES = int(config_update["max_retries"])
        
    return {
        "message": "Agent parameters updated successfully.",
        "active_thresholds": {
            "min_confidence_score": settings.MIN_CONFIDENCE_SCORE,
            "max_hallucination_score": settings.MAX_HALLUCINATION_SCORE,
            "max_self_healing_retries": settings.MAX_RETRIES
        }
    }
