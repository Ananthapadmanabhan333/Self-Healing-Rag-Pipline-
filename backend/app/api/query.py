import asyncio
import time
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import PipelineMetrics, AuditLog
from app.api.auth import get_current_user
from app.core.security import validate_user_query
from app.core.config import settings
from app.core.logging import logger
from app.agents.graph import rag_agent_graph
from app.services.memory import memory_service
from app.services.telemetry import telemetry_service
from app.models.schemas import QueryRequest, QueryResponse, CitationDetail, AgentTraceDetail, SystemMetricsSummary

router = APIRouter(prefix="/query", tags=["Query Pipeline"])

@router.post("", response_model=QueryResponse)
async def query_pipeline(
    payload: QueryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Any = Depends(get_current_user)
):
    """
    Executes the multi-agent Self-Healing RAG pipeline synchronously.
    Handles validation, graph routing, security sanitization, and metric emission.
    """
    start_time = time.time()
    
    # 1. Input Validation and Security Sanity Checks
    sanitized_query = validate_user_query(payload.query)
    
    # Check rate limit (sliding window via Redis)
    from app.db.redis import redis_service
    rate_limit_key = f"rate_limit:{current_user.username if hasattr(current_user, 'username') else 'anonymous'}"
    if not redis_service.check_rate_limit(rate_limit_key, max_requests=settings.RATE_LIMIT_QUERIES_PER_MIN):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please wait before executing further queries."
        )

    logger.info(f"Query Pipeline REST Request: '{sanitized_query[:80]}', User: {current_user.username}")
    
    # Load recent conversation context memory
    # For a real session, we would pass a session_id. Here we assume a default/new trace session.
    chat_history = []
    
    # 2. Formulate Initial State
    initial_state = {
        "query": sanitized_query,
        "rewritten_query": "",
        "subqueries": [],
        "raw_documents": [],
        "reranked_documents": [],
        "generation": "",
        "citations": [],
        "final_response": "",
        "confidence_score": 1.0,
        "hallucination_score": 0.0,
        "groundedness_score": 1.0,
        "source_alignment_score": 1.0,
        "critic_feedback": "",
        "retry_count": 0,
        "max_retries": payload.max_retries,
        "tenant_id": payload.tenant_id,
        "chat_history": chat_history,
        "node_execution_traces": [],
        "token_usage": {"prompt": 0, "completion": 0},
        "total_cost": 0.0
    }
    
    # If the user requested to force a simulated failure:
    if payload.simulate_failure:
        initial_state["query"] += " simulate-failure"

    try:
        # 3. Execute LangGraph compiled state machine
        result = await rag_agent_graph.ainvoke(initial_state)
        
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000.0
        
        # Extrapolate scores
        confidence = float(result.get("confidence_score", 1.0))
        hallucination = float(result.get("hallucination_score", 0.0))
        groundedness = float(result.get("groundedness_score", 1.0))
        alignment = float(result.get("source_alignment_score", 1.0))
        retry_count = int(result.get("retry_count", 0))
        
        tokens = result.get("token_usage", {"prompt": 0, "completion": 0})
        prompt_tokens = tokens.get("prompt", 0)
        completion_tokens = tokens.get("completion", 0)
        cost = float(result.get("total_cost", 0.0))
        
        is_success = confidence >= 0.70
        
        # 4. Record Observability Metrics (Prometheus + SQL db)
        telemetry_service.record_query_metrics(
            latency_ms=latency_ms,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost=cost,
            retry_count=retry_count,
            confidence=confidence,
            hallucination=hallucination,
            groundedness=groundedness,
            alignment=alignment,
            is_success=is_success
        )
        
        # Create pipeline metrics registry
        metric_log = PipelineMetrics(
            latency_ms=int(latency_ms),
            token_usage_prompt=prompt_tokens,
            token_usage_completion=completion_tokens,
            total_cost=cost,
            confidence_score=confidence,
            hallucination_score=hallucination,
            groundedness_score=groundedness,
            retry_count=retry_count,
            is_success=is_success
        )
        db.add(metric_log)
        
        # Log query audit
        audit = AuditLog(
            user_id=current_user.id if hasattr(current_user, 'id') else None,
            action="RAG_QUERY",
            details={
                "query": sanitized_query,
                "latency_ms": latency_ms,
                "is_success": is_success,
                "retries": retry_count
            }
        )
        db.add(audit)
        
        # Map outputs to schemas
        response_citations = [
            CitationDetail(citation_id=c["citation_id"], source=c["source"], page=c.get("page", 0))
            for c in result.get("citations", [])
        ]
        
        response_traces = [
            AgentTraceDetail(node=t["node"], latency_ms=t["latency_ms"], metadata=t.get("metadata"))
            for t in result.get("node_execution_traces", [])
        ]
        
        metrics_summary = SystemMetricsSummary(
            latency_ms=int(latency_ms),
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_cost=cost,
            confidence_score=confidence,
            hallucination_score=hallucination,
            retry_count=retry_count
        )
        
        return QueryResponse(
            query=sanitized_query,
            final_response=result.get("final_response", ""),
            citations=response_citations,
            confidence_score=confidence,
            retry_count=retry_count,
            traces=response_traces,
            metrics=metrics_summary
        )
        
    except Exception as e:
        logger.error("RAG Query execution failed.", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query execution error: {str(e)}"
        )


@router.websocket("/ws/{session_id}")
async def query_websocket(websocket: WebSocket, session_id: str):
    """
    WebSocket channel supporting interactive agent trace streaming, self-healing animations,
    and character token emissions.
    """
    await websocket.accept()
    logger.info(f"WebSocket session established: '{session_id}'")
    
    try:
        while True:
            # Await client query payload
            data = await websocket.receive_json()
            query_text = data.get("query", "")
            tenant_id = data.get("tenant_id", "default")
            simulate_failure = data.get("simulate_failure", False)
            
            if not query_text:
                await websocket.send_json({"event": "error", "data": "Query string is required."})
                continue
                
            sanitized_query = validate_user_query(query_text)
            
            # Formulate state
            state = {
                "query": sanitized_query + (" simulate-failure" if simulate_failure else ""),
                "rewritten_query": "",
                "subqueries": [],
                "raw_documents": [],
                "reranked_documents": [],
                "generation": "",
                "citations": [],
                "final_response": "",
                "confidence_score": 1.0,
                "hallucination_score": 0.0,
                "groundedness_score": 1.0,
                "source_alignment_score": 1.0,
                "critic_feedback": "",
                "retry_count": 0,
                "max_retries": 3,
                "tenant_id": tenant_id,
                "chat_history": [],
                "node_execution_traces": [],
                "token_usage": {"prompt": 0, "completion": 0},
                "total_cost": 0.0
            }
            
            # Execute step-by-step streaming of LangGraph nodes
            async for event_item, metadata in rag_agent_graph.astream(state, stream_mode="updates"):
                # Format transition update payload
                node_name = list(event_item.keys())[0]
                node_payload = event_item[node_name]
                
                await websocket.send_json({
                    "event": "node_complete",
                    "node": node_name,
                    "data": {
                        "retry_count": node_payload.get("retry_count", 0),
                        "confidence_score": node_payload.get("confidence_score"),
                        "hallucination_score": node_payload.get("hallucination_score"),
                        "citations_count": len(node_payload.get("citations", []))
                    }
                })
                
                # If we completed the generator node, simulate word-by-word token stream emission to feel premium
                if node_name == "generator" and node_payload.get("generation"):
                    gen_text = node_payload["generation"]
                    words = gen_text.split(" ")
                    
                    await websocket.send_json({"event": "stream_start"})
                    for word in words:
                        await websocket.send_json({
                            "event": "token",
                            "data": word + " "
                        })
                        # Premium minor delay for visual comfort
                        await asyncio.sleep(0.015)
                    await websocket.send_json({"event": "stream_end"})
            
            # Re-fetch graph output states
            final_res = await rag_agent_graph.ainvoke(state)
            
            # Send completion block
            await websocket.send_json({
                "event": "pipeline_complete",
                "data": {
                    "final_response": final_res.get("final_response"),
                    "citations": final_res.get("citations"),
                    "confidence_score": final_res.get("confidence_score"),
                    "retry_count": final_res.get("retry_count"),
                    "traces": [
                        {"node": t["node"], "latency_ms": t["latency_ms"]}
                        for t in final_res.get("node_execution_traces", [])
                    ]
                }
            })
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket session closed by client: '{session_id}'")
    except Exception as e:
        logger.error(f"WebSocket error in session {session_id}.", exc_info=True)
        try:
            await websocket.send_json({"event": "error", "data": str(e)})
        except Exception:
            pass
