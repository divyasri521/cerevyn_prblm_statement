# Architecture Documentation

## System Design

### Overview

Cerevyn is built on a **Modern Microservices Architecture** with clear separation of concerns:

```
User Layer (Frontend)
        ↓
API Layer (FastAPI)
        ↓
Service Layer (Business Logic)
        ↓
Data Layer (Databases & External Services)
```

---

## Component Details

### 1. Frontend (React + TypeScript)

**Purpose**: User-facing interface for document management and Q&A

**Key Components**:
- `ChatPage`: Main container with layout management
- `DocumentUpload`: Drag-and-drop file upload
- `DocumentList`: Document selection and deletion
- `ChatInterface`: Message display and input
- `Header`: Navigation and metadata
- `Footer`: Links and branding

**State Management** (Zustand):
- `documents`: List of uploaded PDFs
- `messages`: Chat conversation history
- `selectedDocuments`: Currently selected docs
- `isLoading`: Loading state

**Features**:
- Real-time chat interface
- Document selection for scoped queries
- Responsive design (mobile-friendly)
- Source citation display
- Toast notifications

---

### 2. Backend API Layer (FastAPI)

**Purpose**: RESTful API for all backend operations

**Routes**:

#### `/documents`
- `POST /upload` - Upload and index PDF
- `GET /list` - List all documents
- `GET /{id}` - Get document details
- `DELETE /{id}` - Delete document
- `GET /search/by-name` - Search documents

#### `/chat`
- `POST /ask` - Ask question (blocking)
- `POST /ask-stream` - Ask question (streaming)
- `GET /chat-history` - Get chat history

#### `/admin`
- `GET /version` - API version
- `GET /stats` - System statistics

**Middleware**:
- CORS configuration
- Request/response logging (future)
- Authentication (future)

---

### 3. Service Layer

#### PDF Processor (`pdf_processor.py`)
```python
class PDFProcessor:
    extract_text_by_page()  # Get text per page
    chunk_text()            # Split into overlapping chunks
    generate_document_id()  # Unique ID generation
```

**Process**:
1. Read PDF bytes
2. Extract text page-by-page using PyPDF2
3. Split into overlapping chunks (500 words, 100 overlap)
4. Generate unique document ID

**Why Overlapping Chunks?**
- Prevents semantic breaks at chunk boundaries
- Improves context for RAG retrieval
- Reduces "lost information" at chunk edges

---

#### Embeddings Service (`embeddings.py`)
```python
class EmbeddingService:
    generate_embeddings()       # Batch embedding
    _get_openai_embeddings()   # OpenAI API
    _get_local_embeddings()    # Fallback (SentenceTransformer)
    generate_single_embedding()
```

**Features**:
- ✅ OpenAI API (text-embedding-3-small)
- ✅ Automatic fallback to local model
- ✅ Batch processing for efficiency
- ✅ Error handling and logging

**Dimension**: 1536 (for OpenAI embeddings)

---

#### Vector Store (`vector_store.py`)
```python
class VectorStore:
    upsert_vectors()    # Upload embeddings
    search()            # Semantic search
    delete_document()   # Clean up
```

**Integration**: Pinecone (Cloud Vector DB)

**Process**:
1. Generate embeddings for chunks
2. Store with metadata (page number, text preview)
3. Search returns top-K results with scores
4. Filter by document or similarity threshold

---

#### RAG Pipeline (`rag_pipeline.py`)
```python
class RAGPipeline:
    _build_context()          # Format chunks into context
    _build_prompt()           # Engineer prompt
    answer_query()            # Blocking response
    answer_query_streaming()  # Streaming response
```

**RAG Flow**:
```
Query
  ↓
[Embed] Query embedding via OpenAI
  ↓
[Search] Find similar chunks in Pinecone
  ↓
[Retrieve] Get top-5 chunks with metadata
  ↓
[Build Context] Format chunks into readable text
  ↓
[Build Prompt] Create system + context + query
  ↓
[Generate] Call GPT-4 with prompt
  ↓
[Stream] Send response chunks to client
  ↓
[Cite] Include sources with page numbers
  ↓
Answer delivered to user
```

**Prompt Engineering**:
```
System: "You are Cerevyn, an intelligent document analysis assistant..."
Context: "[Source 1 - Page 3]\nFinding 1..."
Query: "What are the main findings?"
```

---

#### Document Manager (`document_manager.py`)
```python
class DocumentManager:
    process_document()  # Full pipeline
    get_document()      # Fetch metadata
    list_documents()    # All documents
    delete_document()   # Remove + cleanup
    search_documents()  # Query by filename
```

**Metadata Storage**:
- File: `documents_metadata.json`
- Upgrade path: PostgreSQL or MongoDB

---

### 4. Data Layer

#### Pinecone Vector Database
- **Purpose**: Semantic search at scale
- **Dimensions**: 1536 (OpenAI embeddings)
- **Index**: `cerevyn-documents`
- **Metadata**: document_id, page_number, chunk_index, text preview

**Query Example**:
```python
results = index.query(
    vector=query_embedding,
    top_k=5,
    filter={"document_id": {"$in": ["doc_1"]}},
    include_metadata=True
)
```

#### Local File Storage
- **PDFs**: Uploaded files (upload/ directory)
- **Metadata**: JSON file (documents_metadata.json)
- **Upgrade path**: S3, Cloud Storage

#### OpenAI APIs
1. **Embeddings API**: text-embedding-3-small
   - Cost: $0.02 per 1M tokens
   - Speed: ~1ms per request
   
2. **Chat API**: GPT-4
   - Cost: $0.03/$0.06 per 1K tokens
   - Quality: State-of-the-art reasoning

---

## Data Flow Diagrams

### Upload Flow
```
Frontend (PDF)
    ↓
/documents/upload
    ↓
PDFProcessor.extract_text_by_page()
    ↓
PDFProcessor.chunk_text()
    ↓
EmbeddingService.generate_embeddings()
    ↓
VectorStore.upsert_vectors()
    ↓
DocumentManager.process_document()
    ↓
Metadata stored locally
    ↓
Response: { document_id, status, metadata }
```

### Query Flow
```
Frontend (Question)
    ↓
/chat/ask
    ↓
RAGPipeline.answer_query()
    ├─ EmbeddingService: Embed query
    ├─ VectorStore: Search for chunks
    ├─ DocumentManager: Retrieve metadata
    ├─ RAGPipeline: Build context
    ├─ RAGPipeline: Engineer prompt
    ├─ OpenAI API: Generate answer
    └─ Format: { answer, sources, response_time }
    ↓
Response streamed to Frontend
```

---

## Scalability Considerations

### Current Limitations
- File storage: Local filesystem (max 1TB)
- Metadata: JSON file (slow queries on 10K+ docs)
- No database: In-memory state lost on restart

### Scaling Upgrades
```
Phase 1: Optimize Current
├─ Add PostgreSQL for metadata
├─ Implement caching layer (Redis)
└─ Add request queueing

Phase 2: Distributed System
├─ Containerize with Docker
├─ Deploy to Kubernetes
├─ Add message queue (RabbitMQ/Kafka)
└─ Implement worker pools

Phase 3: Enterprise
├─ Multi-tenancy support
├─ Advanced security (OAuth2/SAML)
├─ Analytics & monitoring
└─ Custom embedding models
```

---

## Security Architecture

### Current State
- ❌ No authentication
- ❌ No rate limiting
- ❌ No encryption
- ✅ Input validation (file types)
- ✅ Error handling

### Recommended Security Stack
```
Frontend
├─ HTTPS/TLS
├─ CSRF tokens
├─ Content Security Policy
└─ XSS protection

Backend
├─ JWT authentication
├─ API rate limiting (100 req/min)
├─ Input sanitization
├─ SQL injection prevention
├─ CORS whitelist
└─ Request logging

Data
├─ Encryption at rest (AES-256)
├─ Encryption in transit (TLS)
├─ Key management (HashiCorp Vault)
└─ Database encryption
```

---

## Performance Optimization

### Current Optimizations
- ✅ Async API (FastAPI)
- ✅ Batch embeddings
- ✅ Vector DB caching
- ✅ Code splitting (Frontend)

### Future Optimizations
- Implement Redis caching
- Query result caching (5 min TTL)
- Lazy loading components
- Service worker (offline support)
- Database indexing

---

## Monitoring & Logging

### Recommended Stack
```
Logging:
├─ Backend: Structured logging (Python logging)
├─ Frontend: Error tracking (Sentry)
└─ Combined: ELK Stack

Monitoring:
├─ Uptime: UptimeRobot
├─ Performance: DataDog
├─ Errors: Sentry
└─ Analytics: Mixpanel

Alerting:
├─ Slack integration
├─ Email notifications
├─ PagerDuty for critical
└─ Custom webhooks
```

---

## Technology Decisions

### Why FastAPI?
- Modern async/await support
- Automatic OpenAPI documentation
- Type hints for safety
- High performance (near-NodeJS)
- Great community

### Why React?
- Component reusability
- Large ecosystem
- SEO-friendly with Next.js
- Excellent developer experience
- TypeScript support

### Why Pinecone?
- Fully managed (no ops)
- Blazing fast searches
- Built-in metadata filtering
- Scales to billions of vectors
- Free tier for testing

### Why OpenAI?
- State-of-the-art models (GPT-4)
- Reliable API
- Comprehensive documentation
- Cost-effective for prototyping
- Fallback options (Anthropic, Cohere)

---

## Disaster Recovery

### Backup Strategy
```
Vector DB (Pinecone):
└─ Automatic backups

Metadata (Local JSON):
├─ Daily snapshots to S3
├─ Version control (Git)
└─ Multiple copies

User Data:
├─ Daily database backups
├─ Cross-region replication
└─ Point-in-time recovery
```

### Recovery Procedures
1. **Document Loss**: Restore from S3 snapshots
2. **Vector DB Loss**: Regenerate embeddings (batch job)
3. **API Failure**: Failover to standby server
4. **Frontend Issue**: Rollback via Git

---

## Deployment Architecture

### Development
```
localhost:5173 (Frontend)
    ↓
localhost:8000 (Backend)
    ↓
Pinecone (Cloud)
```

### Production
```
Vercel (Frontend)
    ↓ (HTTPS)
Google Cloud Run (Backend)
    ↓ (gRPC)
Pinecone (Vector DB)
AWS S3 (File Storage)
Cloud SQL (Metadata)
```

---

## Timeline

**V1.0** (Current)
- ✅ PDF upload & indexing
- ✅ Semantic search
- ✅ RAG Q&A
- ✅ Source citations

**V1.1** (Next)
- [ ] User authentication
- [ ] Rate limiting
- [ ] Database migration
- [ ] File preview

**V1.5** (Quarter)
- [ ] Multi-language support
- [ ] Custom embeddings
- [ ] Advanced analytics
- [ ] Team collaboration

**V2.0** (Next Year)
- [ ] Enterprise features
- [ ] SSO integration
- [ ] Advanced security
- [ ] Custom models
