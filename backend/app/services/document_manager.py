"""
Document management service - handle storage and metadata
"""
import logging
import json
import os
from typing import List, Dict, Optional
from datetime import datetime
from app.config import settings
from app.services.pdf_processor import PDFProcessor
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)

# Simple file-based metadata store (upgrade to DB in production)
METADATA_FILE = "documents_metadata.json"

class DocumentManager:
    """Manage document storage and metadata"""
    
    def __init__(self):
        self.vector_store = None  # Lazy-initialized on first use
        self.pdf_processor = PDFProcessor()
        self.metadata_store = self._load_metadata()
    
    def _get_vector_store(self) -> VectorStore:
        """Lazy-initialize vector store on first use"""
        if self.vector_store is None:
            self.vector_store = VectorStore()
        return self.vector_store
    
    def _load_metadata(self) -> Dict:
        """Load document metadata from storage"""
        if os.path.exists(METADATA_FILE):
            try:
                with open(METADATA_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading metadata: {e}")
        return {}
    
    def _save_metadata(self) -> None:
        """Save document metadata to storage"""
        try:
            with open(METADATA_FILE, 'w') as f:
                json.dump(self.metadata_store, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")
    
    def process_document(self, filename: str, pdf_bytes: bytes) -> Dict:
        """
        Process and index a new document
        
        Args:
            filename: Original filename
            pdf_bytes: PDF file content
        
        Returns:
            Document metadata
        """
        # Generate document ID
        doc_id = self.pdf_processor.generate_document_id(filename, pdf_bytes)
        
        # Extract text by page
        pages = self.pdf_processor.extract_text_by_page(pdf_bytes)
        
        # Prepare all chunks with page metadata
        all_chunks = []
        chunk_metadata = []
        
        for page_num, page_text in pages:
            chunks = self.pdf_processor.chunk_text(page_text)
            for chunk in chunks:
                all_chunks.append(chunk)
                chunk_metadata.append({
                    "page_number": page_num,
                    "filename": filename
                })
        
        # Index in vector store
        self._get_vector_store().upsert_vectors(
            document_id=doc_id,
            chunks=all_chunks,
            metadata_list=chunk_metadata
        )
        
        # Store metadata
        metadata = {
            "document_id": doc_id,
            "filename": filename,
            "upload_date": datetime.utcnow().isoformat(),
            "page_count": len(pages),
            "chunk_count": len(all_chunks),
            "file_size": len(pdf_bytes)
        }
        
        self.metadata_store[doc_id] = metadata
        self._save_metadata()
        
        logger.info(f"Processed document {doc_id} with {len(all_chunks)} chunks")
        return metadata
    
    def get_document(self, document_id: str) -> Optional[Dict]:
        """Get document metadata"""
        return self.metadata_store.get(document_id)
    
    def list_documents(self) -> List[Dict]:
        """List all documents"""
        return list(self.metadata_store.values())
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document"""
        if document_id in self.metadata_store:
            # Delete from vector store
            self._get_vector_store().delete_document(document_id)
            
            # Delete metadata
            del self.metadata_store[document_id]
            self._save_metadata()
            
            logger.info(f"Deleted document {document_id}")
            return True
        
        return False
    
    def search_documents(self, query: str, limit: int = 10) -> List[Dict]:
        """Search documents by metadata"""
        query_lower = query.lower()
        results = []
        
        for doc in self.metadata_store.values():
            if (query_lower in doc["filename"].lower()):
                results.append(doc)
        
        return results[:limit]
