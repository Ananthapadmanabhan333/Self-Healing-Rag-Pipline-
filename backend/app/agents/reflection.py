import time
from typing import Dict, Any
from app.agents.states import GraphState, AgentTrace
from app.core.logging import logger

async def reflection_node(state: GraphState) -> Dict[str, Any]:
    """
    Reflection Agent Node: Conducts root-cause analysis on low-confidence/hallucinated generations
    and prepares constructive optimization parameters for the query rewriter.
    """
    start_time = time.time()
    query = state.get("query", "")
    generation = state.get("generation", "")
    critic_feedback = state.get("critic_feedback", "")
    retry_count = state.get("retry_count", 0)
    
    logger.info(f"Reflection Agent activated. Root-cause analysis for cycle: {retry_count}")
    
    # Analyze failure reasons
    reasons = []
    if state.get("hallucination_score", 0.0) > 0.15:
        reasons.append("hallucination limit tripped")
    if state.get("confidence_score", 1.0) < 0.85:
        reasons.append("insufficient context depth")
    if state.get("groundedness_score", 1.0) < 0.80:
        reasons.append("unsupported assertions made")
        
    reason_str = ", ".join(reasons) if reasons else "general sub-optimal score parameters"
    
    # Formulate precise feedback to steer the query rewriter on the next attempt
    feedback = (
        f"The previous generation failed due to: {reason_str}. "
        f"Critic feedback was: '{critic_feedback}'. "
        f"Action item: Reformulate queries to specifically target key factual terms related to '{query}', "
        f"avoiding any speculative claims and focusing strictly on documented facts in the corpus."
    )
    
    # Increment retry counter
    new_retry_count = retry_count + 1
    
    end_time = time.time()
    latency = (end_time - start_time) * 1000.0
    
    trace: AgentTrace = {
        "node": "reflection",
        "start_time": start_time,
        "end_time": end_time,
        "latency_ms": latency,
        "metadata": {
            "failure_reasons": reasons,
            "new_retry_count": new_retry_count,
            "feedback_generated": feedback
        }
    }
    
    traces = state.get("node_execution_traces", []) + [trace]
    
    return {
        "retry_count": new_retry_count,
        "critic_feedback": feedback,
        "node_execution_traces": traces
    }
