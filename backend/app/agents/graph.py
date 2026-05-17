from typing import Literal
from langgraph.graph import StateGraph, END
from app.core.config import settings
from app.core.logging import logger
from app.agents.states import GraphState
from app.agents.query_rewriter import query_rewriter_node
from app.agents.retrieval import retrieval_node
from app.agents.reranker import reranker_node
from app.agents.generator import generator_node
from app.agents.critic import critic_node
from app.agents.reflection import reflection_node
from app.agents.final_response import final_response_node

def self_healing_router(state: GraphState) -> Literal["reflection", "final_response_agent"]:
    """
    Conditional router function that decides whether to trigger a self-healing retry loop,
    go to graceful refusal, or deliver a successful final response.
    """
    hallucination_score = state.get("hallucination_score", 0.0)
    groundedness_score = state.get("groundedness_score", 1.0)
    source_alignment = state.get("source_alignment_score", 1.0)
    confidence_score = state.get("confidence_score", 1.0)
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", settings.MAX_RETRIES)
    
    # Validation constraints check
    is_healthy = (
        hallucination_score <= settings.MAX_HALLUCINATION_SCORE and
        groundedness_score >= settings.MIN_GROUNDEDNESS_SCORE and
        source_alignment >= settings.MIN_SOURCE_ALIGNMENT and
        confidence_score >= settings.MIN_CONFIDENCE_SCORE
    )
    
    logger.info(
        f"Routing Decision: Healthy={is_healthy}, Hallucination={hallucination_score:.2f}, "
        f"Groundedness={groundedness_score:.2f}, Confidence={confidence_score:.2f}, Retry Count={retry_count}/{max_retries}"
    )
    
    if not is_healthy:
        if retry_count < max_retries:
            logger.warning(f"Unhealthy RAG response detected! Initiating Self-Healing Cycle {retry_count + 1}...")
            return "reflection"
        else:
            logger.error("RAG pipeline failed to self-heal within maximum retries! Proceeding to graceful refusal.")
            return "final_response_agent"
            
    logger.info("RAG response validated successfully! Directing to final response delivery.")
    return "final_response_agent"


# Initialize the State Graph
workflow = StateGraph(GraphState)

# Register Agent Nodes
workflow.add_node("query_rewriter", query_rewriter_node)
workflow.add_node("retrieval", retrieval_node)
workflow.add_node("reranker", reranker_node)
workflow.add_node("generator", generator_node)
workflow.add_node("critic", critic_node)
workflow.add_node("reflection", reflection_node)
workflow.add_node("final_response_agent", final_response_node)

# Set Entry Point
workflow.set_entry_point("query_rewriter")

# Set Static Transitions
workflow.add_edge("query_rewriter", "retrieval")
workflow.add_edge("retrieval", "reranker")
workflow.add_edge("reranker", "generator")
workflow.add_edge("generator", "critic")

# Configure Self-Healing Conditional Routing
workflow.add_conditional_edges(
    "critic",
    self_healing_router,
    {
        "reflection": "reflection",
        "final_response_agent": "final_response_agent"
    }
)

# Connect Reflection back to Query Rewriter (The Self-Healing Loop!)
workflow.add_edge("reflection", "query_rewriter")

# Connect Final Response to END
workflow.add_edge("final_response_agent", END)

# Compile Compiled Workflow Graph
rag_agent_graph = workflow.compile()
logger.info("LangGraph Self-Healing RAG Pipeline compiled successfully.")
