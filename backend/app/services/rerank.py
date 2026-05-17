from typing import Any, Dict, List
from app.core.logging import logger

class RerankService:
    @staticmethod
    def reciprocal_rank_fusion(
        vector_results: List[Dict[str, Any]], 
        keyword_results: List[Dict[str, Any]], 
        k_const: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Combines two ranked search pools (e.g. Vector Search & BM25 Keyword Search)
        into a single consolidated list using the Reciprocal Rank Fusion (RRF) algorithm.
        """
        rrf_scores: Dict[str, float] = {}
        document_registry: Dict[str, Dict[str, Any]] = {}

        # Process vector matches
        for rank, doc in enumerate(vector_results):
            doc_id = doc["id"]
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + (1.0 / (rank + 1 + k_const))
            document_registry[doc_id] = doc

        # Process keyword matches
        for rank, doc in enumerate(keyword_results):
            doc_id = doc["id"]
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + (1.0 / (rank + 1 + k_const))
            if doc_id not in document_registry:
                document_registry[doc_id] = doc

        # Sort documents by accumulated RRF score
        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
        
        fused_results = []
        for doc_id in sorted_ids:
            doc = document_registry[doc_id]
            doc["rrf_score"] = rrf_scores[doc_id]
            fused_results.append(doc)
            
        return fused_results

    @staticmethod
    def semantic_rerank(
        query: str, 
        documents: List[Dict[str, Any]], 
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Calculates lexical cohesion and overlap metrics between the query and context chunks,
        reranking document pools based on multi-factor similarity.
        """
        if not documents:
            return []
            
        # Clean query tokens
        query_words = set(query.lower().split())
        
        reranked = []
        for doc in documents:
            text = doc.get("text", "").lower()
            
            # Simple character/term matching metric to simulate high-fidelity relevance
            matched_words = sum(1 for w in query_words if w in text)
            word_overlap_ratio = matched_words / len(query_words) if query_words else 0.0
            
            # Blend original search score (similarity or RRF) with local structural overlap
            original_score = doc.get("score") or doc.get("rrf_score") or 0.5
            blended_score = (original_score * 0.6) + (word_overlap_ratio * 0.4)
            
            doc_copy = doc.copy()
            doc_copy["relevance_score"] = blended_score
            reranked.append(doc_copy)
            
        # Sort desc
        reranked.sort(key=lambda x: x["relevance_score"], reverse=True)
        return reranked[:top_k]


# Global Rerank Service Singleton
rerank_service = RerankService()
