# Cerevyn Document Intelligence Platform

> AI-powered document Q&A system using advanced Retrieval-Augmented Generation (RAG)

## 🎯 Overview

Cerevyn is an enterprise-grade platform for intelligent document processing and Q&A. Upload PDFs, ask natural language questions, and get accurate answers with source citations powered by OpenAI's GPT-4 and semantic vector search.

### Key Features

✨ **Core Capabilities**
- 📄 Multi-document PDF upload and indexing
- 🔍 Semantic search with vector embeddings
- 🤖 RAG-powered question answering with GPT-4
- 📍 Precise page references and source citations
- 💬 Real-time streaming responses
- 🎯 Multi-document comparison and analysis

🚀 **Technical Excellence**
- High-performance async API
- Scalable vector database (Pinecone)
- Clean, modular architecture
- Type-safe frontend (TypeScript + React)
- Production-ready deployment

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Frontend (React + TS)                 │
│              Chat UI • Document Manager                 │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP/REST API
                       ▼
┌─────────────────────────────────────────────────────────┐
│               Backend (FastAPI + Python)                │
│   ┌─────────────────────────────────────────────────┐   │
│   │  API Routes                                     │   │
│   │  /documents/upload, /documents/list, /chat/ask  │   │
│   └─────────────────┬───────────────────────────────┘   │
│                     │                                     │
│   ┌─────────────────┴───────────────────────────────┐   │
│   ▼                 ▼                               ▼   │
│  PDF          Embedding          RAG            Document │
│  Processor    Service            Pipeline        Manager │
│  • Extract    • OpenAI           • Query         • Store │
│    text       • Local Models     • Retrieve      • Manage│
│  • Chunk      • Caching          • Generate      • Delete│
│  • Split                          • Stream        │   │
│   └──────────────┬───────────────────────────┬────┘   │
│                  │                           │          │
└──────────────────┼───────────────────────────┼──────────┘
                   │                           │
        ┌──────────▼──────────┐   ┌───────────▼─────────┐
        │  Pinecone Vector DB │   │  File Storage       │
        │  • Embeddings       │   │  • PDF uploads      │
        │  • Semantic search  │   │  • Metadata         │
        │  • Retrieval        │   └─────────────────────┘
        └─────────────────────┘
```

## 🔄 Data Flow

### Document Upload Flow
```
1. User uploads PDF
2. Backend extracts text by page
3. Text chunked with overlap for better context
4. Embeddings generated using OpenAI API
5. Vectors uploaded to Pinecone
6. Metadata stored locally
7. Document ready for queries
```

### Q&A Flow
```
1. User asks question
2. Query embedding generated
3. Semantic search in Pinecone
4. Top-K chunks retrieved with scores
5. Context built from chunks
6. Prompt engineered with context
7. GPT-4 generates answer
8. Response streamed to user
9. Sources cited with page numbers
```

## 📁 Project Structure

```
cerven/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app factory
│   │   ├── config.py            # Settings & environment
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic models
│   │   ├── services/
│   │   │   ├── pdf_processor.py # PDF extraction
│   │   │   ├── embeddings.py    # Embedding generation
│   │   │   ├── vector_store.py  # Pinecone integration
│   │   │   ├── rag_pipeline.py  # RAG orchestration
│   │   │   └── document_manager.py
│   │   └── routes/
│   │       ├── documents.py     # Upload/manage endpoints
│   │       ├── chat.py          # Q&A endpoints
│   │       └── admin.py         # Admin endpoints
│   ├── requirements.txt
│   ├── .env.example
│   ├── .gitignore
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   ├── DocumentUpload.tsx
│   │   │   ├── DocumentList.tsx
│   │   │   └── ChatInterface.tsx
│   │   ├── pages/
│   │   │   └── ChatPage.tsx
│   │   ├── services/
│   │   │   └── api.ts           # API client
│   │   ├── store/
│   │   │   └── appStore.ts      # Zustand state management
│   │   ├── types/
│   │   │   └── index.ts         # TypeScript definitions
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── public/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── package.json
│   └── README.md
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── DEPLOYMENT.md
│
└── README.md (this file)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API Key
- Pinecone API Key

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your API keys

# Run API server
uvicorn app.main:app --reload
```

API available at: `http://localhost:8000`
Docs at: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo 'VITE_API_URL=http://localhost:8000/api' > .env.local

# Start dev server
npm run dev
```

Frontend available at: `http://localhost:5173`

## 📚 API Documentation

### Document Endpoints

**Upload Document**
```
POST /api/documents/upload
Content-Type: multipart/form-data

Body: { file: <PDF file> }

Response:
{
  "document_id": "proposal_a1b2c3",
  "filename": "proposal.pdf",
  "status": "indexed",
  "metadata": {
    "page_count": 42,
    "chunk_count": 156,
    "file_size": 2048000
  }
}
```

**List Documents**
```
GET /api/documents/list

Response:
{
  "total": 5,
  "documents": [{ ... }]
}
```

**Delete Document**
```
DELETE /api/documents/{document_id}
```

### Chat Endpoints

**Ask Question**
```
POST /api/chat/ask
Content-Type: application/json

Body:
{
  "query": "What are the main findings?",
  "document_ids": ["doc_1", "doc_2"],
  "top_k": 5
}

Response:
{
  "answer": "The main findings show...",
  "sources": [
    {
      "chunk_id": "chunk_123",
      "document_id": "doc_1",
      "page_number": 3,
      "similarity_score": 0.95
    }
  ],
  "response_time_ms": 1250
}
```

**Stream Answer**
```
POST /api/chat/ask-stream

Response: Server-Sent Events (newline-delimited JSON)
{"chunk": "The main"}
{"chunk": " findings"}
{"sources": [...], "is_complete": true}
```

## 🧠 Technology Stack

### Backend
- **Framework**: FastAPI (async REST API)
- **PDF Processing**: PyPDF2 (text extraction)
- **Vector DB**: Pinecone (semantic search)
- **Embeddings**: OpenAI API (text-embedding-3-small)
- **LLM**: OpenAI GPT-4 (answer generation)
- **Language**: Python 3.10+
- **Async**: asyncio, httpx

### Frontend
- **Framework**: React 18 + TypeScript
- **Bundler**: Vite
- **Styling**: Tailwind CSS
- **State**: Zustand
- **UI Components**: Custom + Lucide Icons
- **HTTP**: Axios
- **Notifications**: React Hot Toast

## 🔐 Security Considerations

- [ ] Add API key authentication (JWT)
- [ ] Implement rate limiting
- [ ] Add CORS configuration for production
- [ ] Enable file size limits
- [ ] Validate file types
- [ ] Add request logging
- [ ] Implement audit trails
- [ ] Encrypt sensitive data at rest

## 📊 Performance Optimization

### Backend
- ✅ Async processing with FastAPI
- ✅ Batch embedding generation
- ✅ Vector DB caching
- ⏳ Add response caching
- ⏳ Implement connection pooling
- ⏳ Add database indexing

### Frontend
- ✅ Code splitting with Vite
- ✅ Lazy component loading
- ⏳ Implement infinite scroll
- ⏳ Add service worker caching
- ⏳ Optimize bundle size

## 🧪 Testing

```bash
# Backend tests (setup pytest in future)
cd backend
pytest

# Frontend tests (setup vitest in future)
cd frontend
npm run test
```

## 📦 Deployment

### Docker Support (Recommended)
```bash
# Build images
docker-compose build

# Run services
docker-compose up
```

### Cloud Platforms
- **Backend**: AWS Lambda, Google Cloud Run, Heroku
- **Frontend**: Vercel, Netlify, AWS S3 + CloudFront
- **Vector DB**: Managed Pinecone
- **Storage**: AWS S3, Google Cloud Storage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Pinecone Vector DB](https://docs.pinecone.io/)
- [OpenAI API](https://platform.openai.com/docs)
- [RAG Systems](https://arxiv.org/abs/2005.11401)

## 📞 Support & Contact

- 📧 Email: contact@cerevyn.ai
- 🐛 Issues: [GitHub Issues](https://github.com/cerevyn/cerevyn/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/cerevyn/cerevyn/discussions)

---

**Made with ❤️ by the Cerevyn Team**
