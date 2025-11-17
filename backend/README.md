# Cerevyn Document Intelligence - Backend

Backend service for the AI-powered document Q&A system.

## Setup

```bash
cd backend
pip install -r requirements.txt
```

Create `.env` file:
```
OPENAI_API_KEY=your_key
PINECONE_API_KEY=your_key
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=cerevyn-documents
```

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit: http://localhost:8000/docs for API documentation
