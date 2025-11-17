"""
Data models for API requests and responses
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    upload_date: datetime
    page_count: int
    chunk_count: int
    file_size: int

class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    metadata: Optional[DocumentMetadata] = None

class DocumentListResponse(BaseModel):
    total: int
    documents: List[DocumentResponse]

class ChunkResult(BaseModel):
    chunk_id: str
    document_id: str
    page_number: int
    content: str
    similarity_score: float

class ChatRequest(BaseModel):
    query: str
    document_ids: Optional[List[str]] = None
    top_k: Optional[int] = 5
    use_streaming: Optional[bool] = True

class ChatResponse(BaseModel):
    answer: str
    sources: List[ChunkResult]
    document_ids: List[str]
    query: str
    response_time_ms: float

class ChatStreamResponse(BaseModel):
    chunk: str
    sources: Optional[List[ChunkResult]] = None
    is_complete: bool
