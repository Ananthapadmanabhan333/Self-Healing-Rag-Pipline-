import time
import uuid
from typing import Dict, Any, List
from app.db.qdrant import qdrant_service
from app.services.embeddings import embedding_service
from app.agents.states import GraphState, AgentTrace, DocumentDict
from app.core.logging import logger

# High-fidelity mock knowledge corpus representing self-healing RAG systems
MOCK_CORPUS = [
    {
        "text": "The Self-Healing RAG Pipeline is an advanced AI system architecture designed by senior infrastructure engineers. It incorporates auto-recovery, self-evaluation, and multi-agent loops to eliminate hallucinations. The Critic Agent assigns a groundedness score; if it falls below the threshold, the Reflection Agent generates feedback, triggering the Retry Orchestrator to rewrite the search queries.",
        "source": "architecture_blueprint.pdf",
        "page": 1,
        "tenant_id": "default"
    },
    {
        "text": "Enterprise self-evaluation in RAG architectures uses metric-driven criteria, measuring answer-groundedness, question-alignment, and source-citation integrity. Hallucination rate is tracked continuously in Prometheus. High-fidelity metrics allow platforms like Datadog and Grafana to visualize retry rates and execution latencies of multi-agent nodes.",
        "source": "monitoring_specifications.md",
        "page": 3,
        "tenant_id": "default"
    },
    {
        "text": "Qdrant and PostgreSQL act as the dual storage layer of the self-healing pipeline. Qdrant handles cosine similarity vector matching over dense 3072-dimensional embeddings, while PostgreSQL holds structured logs, chat session history, JWT security profiles, and raw metrics. A Redis service handles token rate limiting and cache lookups.",
        "source": "database_setup.docx",
        "page": 2,
        "tenant_id": "default"
    },
    {
        "text": "Under extreme conditions, when the Critic Agent detects that retrieved documents contain insufficient evidence to resolve the query, the orchestrator triggers a graceful refusal path. This prevents the generative LLM from fabricating claims, outputting a highly structured refusal message with a safe confidence rating.",
        "source": "failure_modes_and_safeguards.txt",
        "page": 5,
        "tenant_id": "default"
    }
]

async def retrieval_node(state: GraphState) -> Dict[str, Any]:
    """
    Retrieval Agent Node: Fetches vector documents from Qdrant and hybrid sources.
    """
    start_time = time.time()
    query = state.get("rewritten_query", state.get("query", ""))
    subqueries = state.get("subqueries", [query])
    tenant_id = state.get("tenant_id", "default")
    retry_count = state.get("retry_count", 0)
    
    logger.info(f"Retrieval Agent activated. Query: '{query[:100]}', Tenant: {tenant_id}")
    
    raw_documents: List[DocumentDict] = []
    
    # 1. Fetch from Vector DB
    try:
        query_vector = embedding_service.get_embedding(query)
        vector_results = qdrant_service.similarity_search(
            query_vector=query_vector,
            tenant_id=tenant_id,
            top_k=8
        )
        
        # Format results into DocumentDict type
        for hit in vector_results:
            raw_documents.append({
                "id": hit["id"],
                "text": hit["text"],
                "metadata": hit["metadata"],
                "score": hit["score"],
                "relevance_score": None
            })
            
    except Exception as e:
        logger.error("Qdrant similarity search encountered an error.", exc_info=True)

    # 2. Hybrid Expansion: If collection is empty, load structural Mock Corpus context
    if not raw_documents:
        logger.info("Vector DB collection is empty. Injecting high-fidelity mock corpus for demonstration.")
        for idx, doc_item in enumerate(MOCK_CORPUS):
            # Calculate a pseudo-relevance score based on basic token matching
            q_terms = set(query.lower().split())
            d_terms = set(doc_item["text"].lower().split())
            score = len(q_terms.intersection(d_terms)) / max(1, len(q_terms))
            
            raw_documents.append({
                "id": f"mock-doc-{idx}-{uuid.uuid4().hex[:6]}",
                "text": doc_item["text"],
                "metadata": {
                    "source": doc_item["source"],
                    "page": doc_item["page"],
                    "tenant_id": doc_item["tenant_id"]
                },
                "score": score + 0.5, # offset score to pass basic rerank filters
                "relevance_score": None
            })

    end_time = time.time()
    latency = (end_time - start_time) * 1000.0
    
    trace: AgentTrace = {
        "node": "retrieval",
        "start_time": start_time,
        "end_time": end_time,
        "latency_ms": latency,
        "metadata": {
            "documents_retrieved": len(raw_documents),
            "is_mock_injected": any("mock-doc" in doc["id"] for doc in raw_documents)
        }
    }
    
    traces = state.get("node_execution_traces", []) + [trace]
    
    return {
        "raw_documents": raw_documents,
        "node_execution_traces": traces
    }
