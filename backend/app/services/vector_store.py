"""
Vector store management using Pinecone
"""
import logging
from typing import List, Dict, Optional

try:
    from pinecone import Pinecone
except Exception:
    Pinecone = None

from app.config import settings
from app.services.embeddings import EmbeddingService

logger = logging.getLogger(__name__)

class VectorStore:
    """Manage vector embeddings in Pinecone (gracefully disabled when not configured)."""
    
    def __init__(self):
        logger.info("Initializing vector store...")
        self.pc = None
        self.index = None
        self.embedding_service = None  # Lazy-init
        logger.info("Vector store initialized (embedding service will be lazy-loaded)")
    
    def upsert_vectors(self, 
                      document_id: str, 
                      chunks: List[str],
                      metadata_list: Optional[List[Dict]] = None) -> None:
        """
        Upload chunks and their embeddings to Pinecone (no-op if not configured)
        """
        if not chunks:
            logger.warning(f"No chunks to upsert for document {document_id}")
            return

        if self.index is None:
            logger.info("Vector store is disabled or unavailable — skipping upsert")
            return

        if self.embedding_service is None:
            self.embedding_service = EmbeddingService()

        # Generate embeddings
        embeddings = self.embedding_service.generate_embeddings(chunks)
        
        # Prepare vectors for upsert
        vectors = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{document_id}_chunk_{i}"
            
            metadata = metadata_list[i] if metadata_list else {}
            metadata.update({
                "document_id": document_id,
                "chunk_index": i,
                "text": chunk[:1000],  # Store first 1000 chars for preview
            })
            
            vectors.append((chunk_id, embedding, metadata))
        
        # Upsert to Pinecone
        self.index.upsert(vectors=vectors)
        logger.info(f"Upserted {len(vectors)} vectors for document {document_id}")
    
    def search(self, 
               query: str, 
               top_k: int = 5,
               document_ids: Optional[List[str]] = None,
               threshold: float = 0.0) -> List[Dict]:
        """
        Search for similar chunks (returns empty list if vector store not configured)
        """
        if self.index is None:
            logger.info("Vector store is disabled or unavailable — returning empty search results")
            return []

        if self.embedding_service is None:
            self.embedding_service = EmbeddingService()

        # Generate query embedding
        query_embedding = self.embedding_service.generate_single_embedding(query)
        
        # Build metadata filter
        metadata_filter = None
        if document_ids:
            metadata_filter = {"document_id": {"$in": document_ids}}
        
        # Search in Pinecone
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
            filter=metadata_filter
        )
        
        # Format results
        matches = []
        for match in results.matches:
            if match.score >= threshold:
                matches.append({
                    "chunk_id": match.id,
                    "score": match.score,
                    "metadata": match.metadata,
                    "text": match.metadata.get("text", "")
                })
        
        logger.info(f"Found {len(matches)} matches for query")
        return matches
    
    def delete_document(self, document_id: str) -> None:
        """Delete all vectors for a document (no-op if disabled)"""
        if self.index is None:
            logger.info("Vector store disabled — nothing to delete")
            return

        # Query all chunks for this document
        results = self.index.query(
            vector=[0] * settings.VECTOR_DIMENSION,
            filter={"document_id": {"$eq": document_id}},
            top_k=10000,
            include_metadata=True
        )
        
        # Delete vectors
        chunk_ids = [match.id for match in results.matches]
        if chunk_ids:
            self.index.delete(ids=chunk_ids)
            logger.info(f"Deleted {len(chunk_ids)} vectors for document {document_id}")
