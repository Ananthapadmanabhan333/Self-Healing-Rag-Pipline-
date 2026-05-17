from typing import Any, Dict, List, TypedDict, Optional

class DocumentDict(TypedDict):
    id: str
    text: str
    metadata: Dict[str, Any]
    score: Optional[float]
    relevance_score: Optional[float]

class AgentTrace(TypedDict):
    node: str
    start_time: float
    end_time: float
    latency_ms: float
    metadata: Optional[Dict[str, Any]]

class GraphState(TypedDict):
    """
    Defines the shared memory state managed across the Self-Healing RAG pipeline nodes.
    """
    # Query States
    query: str
    rewritten_query: str
    subqueries: List[str]
    
    # Context & Ingestion States
    raw_documents: List[DocumentDict]
    reranked_documents: List[DocumentDict]
    
    # LLM Output States
    generation: str
    citations: List[Dict[str, Any]]
    final_response: str
    
    # Evaluation / Critic Metrics
    confidence_score: float
    hallucination_score: float
    groundedness_score: float
    source_alignment_score: float
    critic_feedback: str
    
    # Workflow Loop Controls
    retry_count: int
    max_retries: int
    tenant_id: str
    chat_history: List[Dict[str, Any]]
    
    # Tracing & Performance Metrics
    node_execution_traces: List[AgentTrace]
    token_usage: Dict[str, int]  # {"prompt": int, "completion": int}
    total_cost: float
