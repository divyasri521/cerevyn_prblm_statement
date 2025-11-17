"""
Embedding generation and vector store management
"""
import logging
from typing import List, Optional
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Generate embeddings for text chunks"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.dimension = settings.VECTOR_DIMENSION
        self.local_model = None  # Lazy-loaded on first use
    
    def _get_local_model(self):
        """Lazy-load local embedding model (expensive import)"""
        if self.local_model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self.local_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                logger.warning(f"Could not load local embedding model: {e}")
                self.local_model = False  # Mark as failed
        return self.local_model if self.local_model is not False else None
    
    def generate_embeddings(self, texts: List[str], use_openai: bool = True) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of text strings
            use_openai: Whether to use OpenAI or local model
        
        Returns:
            List of embedding vectors
        """
        if use_openai and self.client:
            try:
                return self._get_openai_embeddings(texts)
            except Exception as e:
                logger.error(f"OpenAI embedding failed: {e}, falling back to local model")
                local_model = self._get_local_model()
                if local_model:
                    return self._get_local_embeddings(texts)
                raise
        else:
            local_model = self._get_local_model()
            if local_model:
                return self._get_local_embeddings(texts)
            raise RuntimeError("No embedding service available (no OpenAI key and local model failed)")
    
    def _get_openai_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings from OpenAI API"""
        response = self.client.embeddings.create(
            input=texts,
            model=settings.EMBEDDING_MODEL
        )
        return [item.embedding for item in response.data]
    
    def _get_local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings from local SentenceTransformer model"""
        if not self.local_model:
            raise RuntimeError("Local embedding model not available")
        
        embeddings = self.local_model.encode(texts, convert_to_tensor=False)
        return embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
    
    def generate_single_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        return self.generate_embeddings([text])[0]
