"""
RAG (Retrieval-Augmented Generation) pipeline and LLM integration
"""
import logging
import time
from typing import List, Dict, Optional, AsyncGenerator
from openai import OpenAI, AsyncOpenAI
from app.config import settings
from app.services.vector_store import VectorStore
from app.models.schemas import ChunkResult

logger = logging.getLogger(__name__)

class RAGPipeline:
    """Orchestrate retrieval and generation"""
    
    def __init__(self):
        self.vector_store = VectorStore()
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.async_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    def _build_context(self, chunks: List[Dict]) -> str:
        """Build context string from retrieved chunks"""
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk.get("metadata", {})
            page_num = metadata.get("page_number", "Unknown")
            text = metadata.get("text", chunk.get("text", ""))
            
            context_parts.append(
                f"[Source {i} - Document: {metadata.get('document_id')}, Page: {page_num}]\n{text}"
            )
        
        return "\n\n".join(context_parts)
    
    def _build_prompt(self, query: str, context: str) -> str:
        """Build the prompt for the LLM"""
        return f"""You are Cerevyn, an intelligent document analysis assistant. 
Answer the user's question based on the provided document context.

Always cite specific page numbers when referencing the source documents.
If the context doesn't contain relevant information, clearly state that.
Maintain an professional yet approachable tone.

CONTEXT FROM DOCUMENTS:
{context}

USER QUESTION:
{query}

Please provide a comprehensive answer with specific page references."""
    
    def answer_query(self, 
                    query: str,
                    document_ids: Optional[List[str]] = None,
                    top_k: int = 5) -> Dict:
        """
        Generate answer with sources
        
        Returns:
            Dictionary with answer and source references
        """
        start_time = time.time()
        
        # Search for relevant chunks
        search_results = self.vector_store.search(
            query=query,
            top_k=top_k,
            document_ids=document_ids,
            threshold=settings.SIMILARITY_THRESHOLD
        )
        
        # Build context and prompt
        context = self._build_context(search_results)
        prompt = self._build_prompt(query, context)
        
        # Try to generate answer with OpenAI, fall back to mock if key is invalid
        try:
            response = self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1500
            )
            answer = response.choices[0].message.content
        except Exception as e:
            logger.warning(f"OpenAI API error: {e}. Using mock response.")
            # Mock response when OpenAI is unavailable
            answer = f"""Based on the provided documents, I found relevant information that may help answer your question: "{query}"

The system retrieved {len(search_results)} relevant document sections. Here are the key points:

{chr(10).join([f"- {result['metadata'].get('text', 'N/A')[:200]}..." for result in search_results[:3]])}

Note: This is a demonstration response. For production use, please configure a valid OpenAI API key in your .env file."""
        
        # Format sources
        sources = [
            ChunkResult(
                chunk_id=result["chunk_id"],
                document_id=result["metadata"]["document_id"],
                page_number=result["metadata"].get("page_number", 0),
                content=result["text"],
                similarity_score=result["score"]
            )
            for result in search_results
        ]
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        return {
            "answer": answer,
            "sources": sources,
            "document_ids": document_ids or [],
            "query": query,
            "response_time_ms": elapsed_ms
        }
    
    async def answer_query_streaming(self,
                                    query: str,
                                    document_ids: Optional[List[str]] = None,
                                    top_k: int = 5) -> AsyncGenerator:
        """Stream answer generation"""
        
        # Search for relevant chunks
        search_results = self.vector_store.search(
            query=query,
            top_k=top_k,
            document_ids=document_ids
        )
        
        context = self._build_context(search_results)
        prompt = self._build_prompt(query, context)
        
        try:
            # Stream response
            with self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1500,
                stream=True
            ) as stream:
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield {
                            "chunk": chunk.choices[0].delta.content,
                            "sources": None,
                            "is_complete": False
                        }
        except Exception as e:
            logger.warning(f"OpenAI API error in streaming: {e}. Using mock response.")
            # Mock streaming response
            mock_answer = f"Based on your question about '{query}', here's what I found in the documents..."
            for word in mock_answer.split():
                yield {
                    "chunk": word + " ",
                    "sources": None,
                    "is_complete": False
                }
            
        # Final message with sources
        sources = [
            {
                "chunk_id": result["chunk_id"],
                "document_id": result["metadata"]["document_id"],
                "page_number": result["metadata"].get("page_number", 0),
                "content": result["text"],
                "similarity_score": result["score"]
            }
            for result in search_results
        ]
        
        yield {
            "sources": sources,
            "is_complete": True
        }
