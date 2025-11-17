"""
Admin and system routes
"""
from fastapi import APIRouter
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/stats")
async def get_system_stats() -> dict:
    """Get system statistics (future enhancement)"""
    return {
        "status": "operational",
        "features": [
            "PDF upload and indexing",
            "Semantic search via vector DB",
            "RAG-based Q&A",
            "Streaming responses",
            "Multi-document search"
        ],
        "note": "Implement full metrics collection"
    }

@router.post("/clear-all")
async def clear_all_data() -> dict:
    """
    Clear all data (admin only - add auth in production)
    """
    logger.warning("Clear all data called - add authentication!")
    
    return {
        "message": "Clear operation not implemented",
        "warning": "Add proper authentication before enabling this endpoint"
    }

@router.get("/version")
async def get_version() -> dict:
    """Get API version"""
    return {
        "service": "Cerevyn Document Intelligence",
        "version": "1.0.0",
        "description": "AI-powered PDF Q&A system using RAG"
    }
