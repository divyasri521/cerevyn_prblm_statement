"""
PDF text extraction and processing service
"""
import PyPDF2
import hashlib
from typing import List, Tuple
from io import BytesIO
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Process PDF files and extract text with page information"""
    
    @staticmethod
    def extract_text_by_page(pdf_bytes: bytes) -> List[Tuple[int, str]]:
        """
        Extract text from PDF, organized by page
        
        Returns:
            List of tuples (page_number, text)
        """
        pdf_file = BytesIO(pdf_bytes)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        pages = []
        
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text = page.extract_text()
            if text.strip():
                pages.append((page_num + 1, text))
        
        logger.info(f"Extracted {len(pages)} pages from PDF")
        return pages
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """
        Split text into overlapping chunks for better semantic search
        """
        chunks = []
        words = text.split()
        
        chunk_words = []
        for word in words:
            chunk_words.append(word)
            
            # Create chunk when size reached
            if len(chunk_words) >= chunk_size:
                chunks.append(" ".join(chunk_words))
                # Keep last `overlap` words for next chunk
                chunk_words = chunk_words[-(overlap):]
        
        # Add remaining words
        if chunk_words:
            chunks.append(" ".join(chunk_words))
        
        return [c for c in chunks if c.strip()]
    
    @staticmethod
    def generate_document_id(filename: str, pdf_bytes: bytes) -> str:
        """Generate unique document ID"""
        content_hash = hashlib.sha256(pdf_bytes).hexdigest()[:8]
        return f"{filename.split('.')[0]}_{content_hash}"
