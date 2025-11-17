"""
Document upload and management routes
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from app.services.document_manager import DocumentManager
from app.models.schemas import DocumentResponse, DocumentListResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()
doc_manager = DocumentManager()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> DocumentResponse:
    """
    Upload and process a PDF document
    
    Returns:
        Document metadata with ID
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Read file content
        content = await file.read()
        
        # Process document
        metadata = doc_manager.process_document(file.filename, content)
        
        return DocumentResponse(
            document_id=metadata["document_id"],
            filename=metadata["filename"],
            status="indexed",
            metadata=metadata
        )
    
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
async def list_documents() -> DocumentListResponse:
    """Get list of all uploaded documents"""
    docs = doc_manager.list_documents()
    
    return DocumentListResponse(
        total=len(docs),
        documents=[
            DocumentResponse(
                document_id=doc["document_id"],
                filename=doc["filename"],
                status="indexed",
                metadata=doc
            )
            for doc in docs
        ]
    )

@router.get("/{document_id}")
async def get_document(document_id: str) -> DocumentResponse:
    """Get specific document metadata"""
    doc = doc_manager.get_document(document_id)
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentResponse(
        document_id=doc["document_id"],
        filename=doc["filename"],
        status="indexed",
        metadata=doc
    )

@router.delete("/{document_id}")
async def delete_document(document_id: str) -> dict:
    """Delete a document and its indexed content"""
    if not doc_manager.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully", "document_id": document_id}

@router.get("/search/by-name")
async def search_documents(q: str = Query(..., min_length=1)) -> DocumentListResponse:
    """Search documents by filename"""
    docs = doc_manager.search_documents(q)
    
    return DocumentListResponse(
        total=len(docs),
        documents=[
            DocumentResponse(
                document_id=doc["document_id"],
                filename=doc["filename"],
                status="indexed",
                metadata=doc
            )
            for doc in docs
        ]
    )
