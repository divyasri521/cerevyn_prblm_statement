# API Documentation

## Overview

Cerevyn provides a comprehensive REST API for document management and intelligent Q&A.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Currently no authentication (add in production):
- Future: Bearer token in `Authorization` header
- Future: API key validation

## Endpoints

### Documents

#### Upload Document
```
POST /documents/upload
```

**Request**
- Content-Type: `multipart/form-data`
- Body: PDF file

**Response (200 OK)**
```json
{
  "document_id": "proposal_a1b2c3",
  "filename": "proposal.pdf",
  "status": "indexed",
  "metadata": {
    "document_id": "proposal_a1b2c3",
    "filename": "proposal.pdf",
    "upload_date": "2025-01-20T10:30:00",
    "page_count": 42,
    "chunk_count": 156,
    "file_size": 2048000
  }
}
```

**Errors**
- `400`: Invalid file type (only PDF supported)
- `413`: File too large (max 50MB)
- `500`: Processing error

---

#### List All Documents
```
GET /documents/list
```

**Response (200 OK)**
```json
{
  "total": 3,
  "documents": [
    {
      "document_id": "proposal_a1b2c3",
      "filename": "proposal.pdf",
      "status": "indexed",
      "metadata": { ... }
    }
  ]
}
```

---

#### Get Document Details
```
GET /documents/{document_id}
```

**Parameters**
- `document_id` (path): Unique document identifier

**Response (200 OK)**
```json
{
  "document_id": "proposal_a1b2c3",
  "filename": "proposal.pdf",
  "status": "indexed",
  "metadata": { ... }
}
```

**Errors**
- `404`: Document not found

---

#### Delete Document
```
DELETE /documents/{document_id}
```

**Parameters**
- `document_id` (path): Unique document identifier

**Response (200 OK)**
```json
{
  "message": "Document deleted successfully",
  "document_id": "proposal_a1b2c3"
}
```

**Errors**
- `404`: Document not found

---

#### Search Documents
```
GET /documents/search/by-name?q={query}
```

**Parameters**
- `q` (query): Search term (filename)

**Response (200 OK)**
```json
{
  "total": 2,
  "documents": [...]
}
```

---

### Chat

#### Ask Question
```
POST /chat/ask
```

**Request**
```json
{
  "query": "What are the main findings?",
  "document_ids": ["doc_1", "doc_2"],
  "top_k": 5,
  "use_streaming": false
}
```

**Parameters**
- `query` (string, required): Question text
- `document_ids` (array, optional): Filter to specific documents
- `top_k` (integer, optional): Number of context chunks (default: 5)
- `use_streaming` (boolean, optional): Enable streaming (default: true)

**Response (200 OK)**
```json
{
  "answer": "The main findings show significant improvements...",
  "sources": [
    {
      "chunk_id": "chunk_123",
      "document_id": "proposal_a1b2c3",
      "page_number": 3,
      "content": "Finding 1: ...",
      "similarity_score": 0.95
    }
  ],
  "document_ids": ["proposal_a1b2c3"],
  "query": "What are the main findings?",
  "response_time_ms": 1250
}
```

**Errors**
- `400`: Invalid request
- `500`: Processing error

---

#### Stream Answer
```
POST /chat/ask-stream
```

**Request**
Same as `/chat/ask`

**Response (200 OK)**
Server-Sent Events (newline-delimited JSON)

```
{"chunk":"The main"}
{"chunk":" findings"}
{"chunk":" demonstrate"}
{"sources":[...], "is_complete": true}
```

---

### Admin

#### Get Version
```
GET /admin/version
```

**Response**
```json
{
  "service": "Cerevyn Document Intelligence",
  "version": "1.0.0",
  "description": "AI-powered PDF Q&A system using RAG"
}
```

---

#### Get System Stats
```
GET /admin/stats
```

**Response**
```json
{
  "status": "operational",
  "features": [
    "PDF upload and indexing",
    "Semantic search via vector DB",
    "RAG-based Q&A",
    "Streaming responses",
    "Multi-document search"
  ]
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message description"
}
```

**HTTP Status Codes**
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `404`: Not Found
- `413`: Payload Too Large
- `500`: Internal Server Error

---

## Rate Limiting (Future)

- 100 requests per minute per IP
- 10 uploads per hour per IP

---

## Pagination (Future)

For list endpoints:
```
GET /documents/list?skip=0&limit=20
```

---

## Filtering (Future)

```
GET /documents/list?status=indexed&uploaded_after=2025-01-01
```
