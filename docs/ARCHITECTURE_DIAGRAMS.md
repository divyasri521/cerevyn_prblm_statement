# Architecture Diagram

## System Architecture

```
╔════════════════════════════════════════════════════════════════════════════╗
║                         USER INTERFACE LAYER                              ║
║                                                                            ║
║  ┌──────────────────────────────────────────────────────────────────────┐ ║
║  │                    REACT APPLICATION (Port 5173)                     │ ║
║  │                                                                      │ ║
║  │  ┌────────────────┐  ┌────────────────┐  ┌───────────────────────┐ │ ║
║  │  │  Chat Page     │  │  Document List │  │  Upload Component     │ │ ║
║  │  │  - Messages    │  │  - Select docs │  │  - Drag & drop        │ │ ║
║  │  │  - Sources     │  │  - Delete docs │  │  - Progress indicator │ │ ║
║  │  │  - Real-time   │  │  - Metadata    │  │  - Validation         │ │ ║
║  │  └────────────────┘  └────────────────┘  └───────────────────────┘ │ ║
║  │                                                                      │ ║
║  │  State Management (Zustand): documents, messages, selected, loading │ ║
║  │  API Client (Axios): upload, chat, delete                          │ ║
║  └────────────────────────────────────────────────────────────────────┘ ║
║                                  │                                        ║
║                                  │ HTTP/REST (JSON)                       ║
║                                  ▼                                        ║
╠════════════════════════════════════════════════════════════════════════════╣
║                          API LAYER (FastAPI)                             ║
║                        (Port 8000, /docs for swagger)                   ║
║                                                                            ║
║  ┌──────────────────────────────────────────────────────────────────────┐ ║
║  │  ROUTES                                                              │ ║
║  │  ┌────────────────┐  ┌────────────────┐  ┌───────────────────────┐ │ ║
║  │  │ /documents     │  │ /chat          │  │ /admin                │ │ ║
║  │  │ - POST upload  │  │ - POST ask     │  │ - GET version         │ │ ║
║  │  │ - GET list     │  │ - POST stream  │  │ - GET stats           │ │ ║
║  │  │ - GET by id    │  │ - GET history  │  │ - POST clear (auth)   │ │ ║
║  │  │ - DELETE id    │  └────────────────┘  └───────────────────────┘ │ ║
║  │  │ - GET search   │                                                 │ ║
║  │  └────────────────┘                                                 │ ║
║  │                                  │                                  │ ║
║  │  MIDDLEWARE: CORS, Error Handling, Logging                         │ ║
║  └──────────────────────────────────────────────────────────────────────┘ ║
║                                  │                                        ║
║                                  ▼                                        ║
║  ┌──────────────────────────────────────────────────────────────────────┐ ║
║  │  SERVICES (Business Logic)                                           │ ║
║  │                                                                      │ ║
║  │  ┌────────────────┐  ┌────────────────┐  ┌───────────────────────┐ │ ║
║  │  │ PDF Processor  │  │ Embeddings Svc │  │ Vector Store (Pincne)│ │ ║
║  │  │                │  │                │  │                       │ ║
║  │  │ extract_text() │  │ gen_embeddings │  │ upsert_vectors()      │ │ ║
║  │  │ chunk_text()   │  │ (OpenAI/Local) │  │ search()              │ │ ║
║  │  │ generate_id()  │  │ fallback logic │  │ delete_document()     │ │ ║
║  │  └────────────────┘  └────────────────┘  └───────────────────────┘ │ ║
║  │                                                                      │ ║
║  │  ┌──────────────────┐       ┌─────────────────────────────────┐    │ ║
║  │  │ Document Manager │       │ RAG Pipeline                    │    │ ║
║  │  │                  │       │                                 │    │ ║
║  │  │ process()        │       │ answer_query()                  │    │ ║
║  │  │ get()            │       │ answer_query_streaming()        │    │ ║
║  │  │ list()           │       │ _build_context()                │    │ ║
║  │  │ delete()         │       │ _build_prompt()                 │    │ ║
║  │  │ search()         │       │ (Orchestrates all services)     │    │ ║
║  │  └──────────────────┘       └─────────────────────────────────┘    │ ║
║  │                                                                      │ ║
║  └──────────────────────────────────────────────────────────────────────┘ ║
║                                  │                                        ║
║                                  ▼                                        ║
╠════════════════════════════════════════════════════════════════════════════╣
║                        DATA & EXTERNAL SERVICES                           ║
║                                                                            ║
║  ┌────────────────────┐  ┌───────────────────┐  ┌──────────────────┐  ║
║  │ OPENAI APIs        │  │ PINECONE          │  │ LOCAL FILE       │  ║
║  │                    │  │ VECTOR DATABASE   │  │ STORAGE          │  ║
║  │ • Embeddings       │  │                   │  │                  │  ║
║  │   model: text-     │  │ • Index:          │  │ • PDFs           │  ║
║  │   embedding-3-small│  │   cerevyn-docs    │  │   (uploads/)     │  ║
║  │   cost: $0.02/1M   │  │                   │  │                  │  ║
║  │   speed: ~1ms      │  │ • Dimensions:     │  │ • Metadata JSON  │  ║
║  │                    │  │   1536            │  │   (docs_meta.    │  ║
║  │ • Chat             │  │                   │  │    json)         │  ║
║  │   model: gpt-4     │  │ • Features:       │  │                  │  ║
║  │   temp: 0.7        │  │   - Metadata filt │  │ Upgrade Path:    │  ║
║  │   max_tokens: 1500 │  │   - Hybrid search │  │ → S3 + DynamoDB  │  ║
║  │   cost: $0.03/$0.06│  │   - Upsert/delete │  └──────────────────┘  ║
║  │                    │  │                   │                         ║
║  └────────────────────┘  └───────────────────┘                         ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
```

---

## Data Flow: Document Upload

```
┌──────────────┐
│ User Uploads │
│ PDF File     │
└──────┬───────┘
       │ POST /documents/upload
       ▼
┌──────────────────────┐
│ DocumentUpload.tsx   │
│ - Validate file      │
│ - Check size < 50MB  │
│ - Check .pdf ext     │
└──────┬───────────────┘
       │ multipart/form-data
       ▼
┌──────────────────────┐
│ /documents/upload    │
│ FastAPI Route        │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ DocumentManager.process_document()   │
└──────┬───────────────────────────────┘
       │
       ├─► PDFProcessor.extract_text_by_page()
       │   ├─ Read PDF bytes
       │   ├─ Extract per page (PyPDF2)
       │   └─ Return: [(page_num, text), ...]
       │
       ├─► PDFProcessor.chunk_text()
       │   ├─ Split 500 word chunks
       │   ├─ 100 word overlap
       │   └─ Return: [chunk1, chunk2, ...]
       │
       ├─► EmbeddingService.generate_embeddings()
       │   ├─ Call OpenAI API or local model
       │   └─ Return: [[1536-dim vector], ...]
       │
       ├─► VectorStore.upsert_vectors()
       │   ├─ Create vectors with metadata
       │   ├─ Upload to Pinecone
       │   └─ Store: page_number, document_id, etc
       │
       └─► DocumentManager._save_metadata()
           ├─ Store in documents_metadata.json
           └─ Record: doc_id, filename, pages, chunks, etc
       │
       ▼
┌──────────────────────┐
│ Return Response      │
│ {                    │
│   document_id: "...",│
│   status: "indexed", │
│   metadata: {...}    │
│ }                    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Frontend Updates     │
│ - Add to doc list    │
│ - Show toast success │
│ - Enable chat        │
└──────────────────────┘
```

---

## Data Flow: Query & Answer

```
┌──────────────┐
│ User Types   │
│ Question     │
└──────┬───────┘
       │ POST /chat/ask
       ├─ query: "What are findings?"
       ├─ document_ids: ["doc_1"]
       └─ top_k: 5
       ▼
┌──────────────────────────┐
│ ChatInterface.tsx        │
│ - Validate input         │
│ - Add to messages        │
│ - Show loading state     │
└──────┬──────────────────┘
       │ JSON payload
       ▼
┌──────────────────────────┐
│ /chat/ask (FastAPI)      │
│ Route Handler            │
└──────┬──────────────────┘
       │
       ▼
┌───────────────────────────────────────┐
│ RAGPipeline.answer_query()            │
└──────┬────────────────────────────────┘
       │
       ├─► EmbeddingService.generate_single_embedding(query)
       │   ├─ OpenAI: "What are findings?" → [1536-dim]
       │   └─ ~1-2ms
       │
       ├─► VectorStore.search()
       │   ├─ Query Pinecone index
       │   ├─ Filter: document_id = "doc_1"
       │   ├─ Retrieve: top_k=5
       │   └─ Result: [
       │       {chunk_id, score: 0.95, text, metadata},
       │       {chunk_id, score: 0.87, text, metadata},
       │       ...
       │     ]
       │   ~50-200ms
       │
       ├─► RAGPipeline._build_context()
       │   ├─ Format chunks + metadata
       │   └─ Result:
       │       [Source 1 - Page 3]
       │       Finding 1: ...
       │       [Source 2 - Page 5]
       │       Finding 2: ...
       │
       ├─► RAGPipeline._build_prompt()
       │   ├─ System prompt
       │   ├─ Context (chunks)
       │   ├─ User query
       │   └─ Result: Full prompt ready for GPT-4
       │
       ├─► OpenAI Chat Completion
       │   ├─ model: "gpt-4"
       │   ├─ prompt: <full prompt>
       │   ├─ temperature: 0.7
       │   ├─ max_tokens: 1500
       │   └─ Result: "The main findings show..."
       │   ~2-5s
       │
       └─► Format Response
           ├─ answer: "The main findings..."
           ├─ sources: [{chunk_id, page_number, content}]
           ├─ response_time_ms: 3500
           └─ Return JSON
       │
       ▼
┌──────────────────────────┐
│ ChatInterface.tsx        │
│ - Receive response       │
│ - Add assistant message  │
│ - Show sources           │
│ - Stop loading           │
└──────────────────────────┘
```

---

## Component Interaction

```
┌─────────────────────────────────────────────────────────────┐
│                      ChatPage (Main)                        │
│                                                             │
│  State: documents, messages, selectedDocs, loading          │
│                                                             │
│  ┌─────────────────────┐     ┌──────────────────────┐      │
│  │   Left Sidebar      │     │   Right Main Area    │      │
│  │                     │     │                      │      │
│  │ ┌───────────────┐   │     │  ┌────────────────┐  │      │
│  │ │  Header       │   │     │  │  Header        │  │      │
│  │ │ (Cerevyn logo)│   │     │  │ (Doc count)    │  │      │
│  │ └───────────────┘   │     │  └────────────────┘  │      │
│  │                     │     │                      │      │
│  │ ┌───────────────┐   │     │  ┌────────────────┐  │      │
│  │ │ Upload Area   │   │     │  │ Chat Messages  │  │      │
│  │ │               │   │     │  │                │  │      │
│  │ │ - Drag zone   │   │     │  │ ┌────────────┐ │  │      │
│  │ │ - Input file  │   │     │  │ │ User msg   │ │  │      │
│  │ │ - Loading bar │   │     │  │ └────────────┘ │  │      │
│  │ └───────────────┘   │     │  │ ┌────────────┐ │  │      │
│  │                     │     │  │ │ Assistant  │ │  │      │
│  │ ┌───────────────┐   │     │  │ │ + Sources  │ │  │      │
│  │ │ Doc List      │   │     │  │ └────────────┘ │  │      │
│  │ │               │   │     │  │                │  │      │
│  │ │ ☐ proposal.pdf│◄─┼────►│  │ (scrollable)  │  │      │
│  │ │ ☑ report.pdf  │   │     │  │                │  │      │
│  │ │ ☐ analysis.pdf│   │     │  └────────────────┘  │      │
│  │ │               │   │     │                      │      │
│  │ │ [Delete] [X]  │   │     │  ┌────────────────┐  │      │
│  │ │               │   │     │  │ Input + Send   │  │      │
│  │ │ 3 documents   │   │     │  │                │  │      │
│  │ │ 1 selected    │   │     │  │ [Type question]│  │      │
│  │ └───────────────┘   │     │  │ [Send] button  │  │      │
│  │                     │     │  └────────────────┘  │      │
│  │ ┌───────────────┐   │     │  ┌────────────────┐  │      │
│  │ │ Footer        │   │     │  │ Footer         │  │      │
│  │ └───────────────┘   │     │  └────────────────┘  │      │
│  │                     │     │                      │      │
│  └─────────────────────┘     └──────────────────────┘      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
      │                              │
      │ handleUpload()               │ handleSendMessage()
      │ onToggle()                   │ onSendMessage()
      │ onDelete()                   │ addMessage()
      │                              │
      ▼                              ▼
   API.uploadDocument()           API.askQuestion()
   API.deleteDocument()           RAGPipeline.answer_query()
   DocumentManager.process()      DocumentManager + Embeddings
                                  VectorStore.search()
                                  OpenAI.create()
```

---

## Error Handling Flow

```
┌─ PDF Upload ─────────────────┐
│                              │
├─ Validation Errors:          │
│  ├─ Not PDF → 400 Bad Request│
│  ├─ Too large → 413 Payload  │
│  └─ Corrupt → 500 Server     │
│                              │
├─ Processing Errors:          │
│  ├─ PDF corrupt → Retry      │
│  ├─ Embedding fail → Fallback│
│  └─ Vector DB down → Queue   │
│                              │
└─ Success                     │
   └─ Return document_id       │

┌─ Query/Chat ──────────────────┐
│                               │
├─ Input Errors:                │
│  ├─ Empty query → Toast       │
│  ├─ No docs → Toast           │
│  └─ Invalid request → 400     │
│                               │
├─ Retrieval Errors:            │
│  ├─ Vector DB fail → Retry    │
│  ├─ No results → Empty answer │
│  └─ Timeout → Error message   │
│                               │
├─ Generation Errors:           │
│  ├─ API fail → Retry          │
│  ├─ Rate limit → Queue        │
│  └─ Model error → Fallback    │
│                               │
└─ Success                      │
   └─ Return answer + sources   │
```

---

## Scalability Path

```
CURRENT (V1.0)
└─ Single instance
   ├─ FastAPI server
   ├─ React SPA
   ├─ Pinecone vector DB
   └─ Local file storage
   
OPTIMIZED (V1.1)
└─ Add infrastructure
   ├─ Redis caching
   ├─ Database (PostgreSQL)
   ├─ Better error handling
   └─ Monitoring/logging

DISTRIBUTED (V2.0)
└─ Horizontal scaling
   ├─ Load balancer
   ├─ Multiple API servers
   ├─ Message queue (RabbitMQ)
   ├─ Worker pools
   ├─ Cloud file storage (S3)
   └─ Database replication

ENTERPRISE (V3.0)
└─ Multi-tenancy
   ├─ Kubernetes cluster
   ├─ Microservices
   ├─ Advanced security
   ├─ Custom models
   ├─ On-premise option
   └─ 24/7 support
```

---

This architecture is designed to be:
- ✅ **Modular**: Easy to swap components
- ✅ **Scalable**: From single server to enterprise
- ✅ **Maintainable**: Clear separation of concerns
- ✅ **Testable**: Each layer can be tested independently
- ✅ **Extensible**: Easy to add new features
