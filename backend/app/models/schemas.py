from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field

# Authentication Schemas
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: str = "viewer"  # 'admin', 'operator', 'viewer'


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None


# RAG Query Schemas
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    tenant_id: str = "default"
    max_retries: int = 3
    simulate_failure: bool = False


class CitationDetail(BaseModel):
    citation_id: int
    source: str
    page: Any


class AgentTraceDetail(BaseModel):
    node: str
    latency_ms: float
    metadata: Optional[Dict[str, Any]] = None


class SystemMetricsSummary(BaseModel):
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    total_cost: float
    confidence_score: float
    hallucination_score: float
    retry_count: int


class QueryResponse(BaseModel):
    query: str
    final_response: str
    citations: List[CitationDetail]
    confidence_score: float
    retry_count: int
    traces: List[AgentTraceDetail]
    metrics: SystemMetricsSummary


# Ingestion Schemas
class FileUploadResponse(BaseModel):
    filename: str
    tenant_id: str
    chunks_count: int
    indexing_status: str


# Real-time WebSocket Event Envelope
class WebSocketEvent(BaseModel):
    event: str  # 'node_start', 'node_end', 'token_stream', 'pipeline_complete', 'error'
    node: Optional[str] = None
    data: Any
