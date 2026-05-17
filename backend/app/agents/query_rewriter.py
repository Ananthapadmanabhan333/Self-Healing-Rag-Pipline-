import json
import time
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.core.logging import logger
from app.agents.states import GraphState, AgentTrace

# System prompt for query optimization
REWRITER_PROMPT = """You are an elite Retrieval Query Optimizer. 
Your task is to analyze the user's raw question and previous conversation history, and reformulate it into a highly search-optimized query.
Additionally, decompose the query into 2-3 distinct semantic sub-queries/keywords for hybrid vector search.

If the user query is already optimal, preserve it but still generate sub-queries.
Return your response STRICTLY as a JSON object with keys:
"rewritten_query": "Optimized text representation",
"subqueries": ["sub-query 1", "sub-query 2"]
"""

async def query_rewriter_node(state: GraphState) -> Dict[str, Any]:
    """
    Query Rewriter Node: Expands search query semantics and outputs target subqueries.
    """
    start_time = time.time()
    query = state.get("query", "")
    chat_history = state.get("chat_history", [])
    retry_count = state.get("retry_count", 0)
    critic_feedback = state.get("critic_feedback", "")
    
    logger.info(f"Query Rewriter Agent activated. Query: '{query[:100]}', Retry Cycle: {retry_count}")
    
    # If self-healing is active, fold critic feedback into the expansion
    guidance_context = f"\n[Self-Healing Guidance: Previous retrieval was unsuccessful. Critic feedback: '{critic_feedback}']" if retry_count > 0 else ""
    
    rewritten_query = query
    subqueries = [query]
    prompt_tokens = 0
    completion_tokens = 0
    cost = 0.0

    if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "mock_key":
        try:
            llm = ChatOpenAI(
                model=settings.PRIMARY_LLM_MODEL, 
                openai_api_key=settings.OPENAI_API_KEY,
                temperature=0.1
            )
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", REWRITER_PROMPT),
                ("user", "History: {history}\n\nQuery: {query}{guidance}\n\nReturn JSON:")
            ])
            
            chain = prompt | llm
            history_str = json.dumps(chat_history[-4:]) if chat_history else "None"
            
            response = await chain.ainvoke({
                "history": history_str,
                "query": query,
                "guidance": guidance_context
            })
            
            # Record Token Telemetry
            if response.response_metadata:
                usage = response.response_metadata.get("token_usage", {})
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)
                # GPT-4-turbo approximate cost (per 1K tokens: prompt=$0.01, completion=$0.03)
                cost = (prompt_tokens * 0.01 + completion_tokens * 0.03) / 1000.0

            # Parse structural JSON
            raw_text = response.content
            cleaned = raw_text.strip().replace("```json", "").replace("```", "")
            data = json.loads(cleaned)
            rewritten_query = data.get("rewritten_query", query)
            subqueries = data.get("subqueries", [query])
            
        except Exception as e:
            logger.error("Failed to run ChatOpenAI for Query Rewriter. Falling back to rules.", exc_info=True)
            # Heuristic Rule expansion
            rewritten_query = f"{query} details and core technical explanations"
            subqueries = [query, f"{query} technical concept", "system definition"]
    else:
        # High-fidelity mock rewriter logic for offline operation
        time.sleep(0.5)  # Simulate processing latency
        rewritten_query = f"Synthesized understanding: {query} with architectural focus"
        subqueries = [query, f"architectural analysis of {query}", f"{query} best practices"]
        
    end_time = time.time()
    latency = (end_time - start_time) * 1000.0
    
    trace: AgentTrace = {
        "node": "query_rewriter",
        "start_time": start_time,
        "end_time": end_time,
        "latency_ms": latency,
        "metadata": {
            "rewritten_query": rewritten_query,
            "subqueries_count": len(subqueries),
            "retry_cycle": retry_count
        }
    }
    
    # Merge existing traces and usage states
    traces = state.get("node_execution_traces", []) + [trace]
    token_usage = state.get("token_usage", {"prompt": 0, "completion": 0})
    token_usage["prompt"] += prompt_tokens
    token_usage["completion"] += completion_tokens
    
    return {
        "rewritten_query": rewritten_query,
        "subqueries": subqueries,
        "node_execution_traces": traces,
        "token_usage": token_usage,
        "total_cost": state.get("total_cost", 0.0) + cost
    }
