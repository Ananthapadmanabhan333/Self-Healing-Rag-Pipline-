import time
from typing import Dict, Any
from app.agents.states import GraphState, AgentTrace
from app.core.logging import logger

async def final_response_node(state: GraphState) -> Dict[str, Any]:
    """
    Final Response Agent Node: Generates the finalized API payload,
    incorporating structured answers, citations, and confidence values.
    Also handles elegant system refusals when evidence remains inadequate.
    """
    start_time = time.time()
    generation = state.get("generation", "")
    citations = state.get("citations", [])
    confidence_score = state.get("confidence_score", 1.0)
    retry_count = state.get("retry_count", 0)
    
    logger.info(f"Final Response Agent activated. Confidence: {confidence_score:.2f}, Retries: {retry_count}")
    
    final_response = generation
    is_refusal = False
    
    # Check if the generator output signals insufficient evidence, or if we reached maximum retries and remain unhealthy
    if "insufficient_context_evidence" in generation.lower() or confidence_score < 0.70:
        is_refusal = True
        confidence_score = 0.50
        final_response = (
            "### ⚠️ Zero-Hallucination Guardrail Triggered\n\n"
            "My autonomous multi-agent validation engine has conducted multiple deep search and self-evaluation "
            "cycles, but was unable to find sufficiently grounded, verified facts in our knowledge base "
            "to answer your query accurately.\n\n"
            "**System Actions Performed:**\n"
            f"- **Vector & Keyword Searches:** Checked tenant collection pools.\n"
            f"- **Self-Healing Retries:** Attempted {retry_count} query reformulations and backoffs.\n"
            "- **Hallucination Shield:** Suspended generative output to maintain strict citation standards.\n\n"
            "*Please upload the appropriate reference files (.pdf, .docx, .md) to the ingestion dashboard to expand my knowledge capacity.*"
        )
        citations = []

    end_time = time.time()
    latency = (end_time - start_time) * 1000.0
    
    trace: AgentTrace = {
        "node": "final_response",
        "start_time": start_time,
        "end_time": end_time,
        "latency_ms": latency,
        "metadata": {
            "confidence_score": confidence_score,
            "is_refusal": is_refusal,
            "retry_count": retry_count
        }
    }
    
    traces = state.get("node_execution_traces", []) + [trace]
    
    return {
        "final_response": final_response,
        "citations": citations,
        "confidence_score": confidence_score,
        "node_execution_traces": traces
    }
