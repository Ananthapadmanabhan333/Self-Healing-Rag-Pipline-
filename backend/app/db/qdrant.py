from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from qdrant_client.http.exceptions import UnexpectedResponse
from app.core.config import settings
from app.core.logging import logger

class QdrantService:
    def __init__(self):
        self.client: Optional[QdrantClient] = None
        self.collection_name = settings.VECTOR_DB_COLLECTION
        
    def connect(self):
        """
        Initializes synchronous connections to the Qdrant Vector DB instance.
        """
        if self.client is None:
            try:
                self.client = QdrantClient(
                    url=settings.QDRANT_URL,
                    api_key=settings.QDRANT_API_KEY,
                    timeout=10
                )
                self.ensure_collection()
                logger.info(f"Connected to Qdrant successfully at {settings.QDRANT_URL}.")
            except Exception as e:
                logger.error("Failed to establish Qdrant Vector DB connection.", exc_info=True)
                # Keep client as None but do not halt entire boot sequence in case of transient issues
                self.client = None

    def ensure_collection(self):
        """
        Guarantees that the required vector collection is created with custom configurations.
        """
        if not self.client:
            return
            
        try:
            collections = self.client.get_collections()
            exist = any(c.name == self.collection_name for c in collections.collections)
            
            if not exist:
                logger.info(f"Creating Qdrant collection: '{self.collection_name}'...")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=qmodels.VectorParams(
                        size=settings.EMBEDDING_DIMENSION,
                        distance=qmodels.Distance.COSINE
                    )
                )
                logger.info(f"Qdrant collection '{self.collection_name}' initialized.")
        except UnexpectedResponse as e:
            logger.error(f"Error checking/creating Qdrant collection {self.collection_name}.", exc_info=True)

    def insert_chunks(
        self, 
        ids: List[str], 
        vectors: List[List[float]], 
        payloads: List[Dict[str, Any]]
    ) -> bool:
        """
        Bulk uploads document chunks, text payloads and embeddings into the Qdrant Vector DB.
        """
        if not self.client:
            self.connect()
            if not self.client:
                return False
                
        try:
            points = [
                qmodels.PointStruct(
                    id=ids[i],
                    vector=vectors[i],
                    payload=payloads[i]
                )
                for i in range(len(ids))
            ]
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            return True
        except Exception as e:
            logger.error("Failed to perform Qdrant batch upsert.", exc_info=True)
            return False

    def similarity_search(
        self,
        query_vector: List[float],
        tenant_id: str = "default",
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves matching vectors from Qdrant, filtered strictly by tenant_id.
        """
        if not self.client:
            self.connect()
            if not self.client:
                return []
                
        try:
            # Enforce multi-tenant namespace isolation
            filter_conditions = [
                qmodels.FieldCondition(
                    key="tenant_id",
                    match=qmodels.MatchValue(value=tenant_id)
                )
            ]
            
            # Incorporate additional custom metadata filters if passed
            if filters:
                for k, v in filters.items():
                    filter_conditions.append(
                        qmodels.FieldCondition(
                            key=k,
                            match=qmodels.MatchValue(value=v)
                        )
                    )
                    
            query_filter = qmodels.Filter(must=filter_conditions)
            
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                query_filter=query_filter,
                limit=top_k,
                with_payload=True
            )
            
            output = []
            for hit in results:
                if hit.payload:
                    output.append({
                        "id": hit.id,
                        "score": hit.score,
                        "text": hit.payload.get("text", ""),
                        "metadata": hit.payload.get("metadata", {})
                    })
            return output
            
        except Exception as e:
            logger.error("Failed executing similarity search in Qdrant.", exc_info=True)
            return []


# Global Qdrant Service Singleton
qdrant_service = QdrantService()
