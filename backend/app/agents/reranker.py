import time
from typing import Dict, Any, List
from app.services.rerank import rerank_service
from app.agents.states import GraphState, AgentTrace, DocumentDict
from app.core.config import settings
from app.core.logging import logger

async def reranker_node(state: GraphState) -> Dict[str, Any]:
    """
    Reranker Agent Node: Evaluates document scores against query semantics,
    compressing contexts down to top-k elements.
    """
    start_time = time.time()
    query = state.get("rewritten_query", state.get("query", ""))
    raw_docs = state.get("raw_documents", [])
    
    logger.info(f"Reranker Agent activated. Reranking {len(raw_docs)} documents against: '{query[:60]}'")
    
    # Run structural semantic reranker
    reranked_docs = rerank_service.semantic_rerank(
        query=query,
        documents=raw_docs,
        top_k=settings.TOP_K_RERANKED
    )
    
    end_time = time.time()
    latency = (end_time - start_time) * 1000.0
    
    trace: AgentTrace = {
        "node": "reranker",
        "start_time": start_time,
        "end_time": end_time,
        "latency_ms": latency,
        "metadata": {
            "initial_docs_count": len(raw_docs),
            "reranked_docs_count": len(reranked_docs),
            "top_score": reranked_docs[0]["relevance_score"] if reranked_docs else 0.0
        }
    }
    
    traces = state.get("node_execution_traces", []) + [trace]
    
    return {
        "reranked_documents": reranked_docs,
        "node_execution_traces": traces
    }
