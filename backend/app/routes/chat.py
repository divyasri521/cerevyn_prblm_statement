"""
Chat and Q&A routes
"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import List, Optional
from app.services.rag_pipeline import RAGPipeline
from app.models.schemas import ChatRequest, ChatResponse
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter()
rag_pipeline = RAGPipeline()

@router.post("/ask")
async def ask_question(request: ChatRequest) -> ChatResponse:
    """
    Ask a question about uploaded documents
    
    Args:
        query: The question to ask
        document_ids: Optional list of specific documents to search
        top_k: Number of context chunks to retrieve
        use_streaming: Whether to stream the response
    
    Returns:
        Answer with source references
    """
    try:
        result = rag_pipeline.answer_query(
            query=request.query,
            document_ids=request.document_ids,
            top_k=request.top_k or 5
        )
        
        return ChatResponse(**result)
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ask-stream")
async def ask_question_stream(request: ChatRequest) -> StreamingResponse:
    """
    Stream answer generation for better UX
    """
    try:
        async def generate():
            async for chunk in rag_pipeline.answer_query_streaming(
                query=request.query,
                document_ids=request.document_ids,
                top_k=request.top_k or 5
            ):
                # Send JSON-formatted chunks
                yield json.dumps(chunk) + "\n"
        
        return StreamingResponse(generate(), media_type="application/x-ndjson")
    
    except Exception as e:
        logger.error(f"Error in streaming query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat-history")
async def get_chat_history(limit: int = Query(50, ge=1, le=500)) -> dict:
    """
    Get recent chat history (future enhancement)
    For now, returns a placeholder
    """
    return {
        "message": "Chat history feature coming soon",
        "note": "Implement persistent storage for chat history"
    }
