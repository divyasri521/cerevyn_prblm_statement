# Deployment Guide

## Environment Setup

### Local Development

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
echo 'VITE_API_URL=http://localhost:8000/api' > .env.local
npm run dev
```

### Docker Deployment

```bash
# Build images
docker-compose build

# Run services
docker-compose up

# In production
docker-compose -f docker-compose.prod.yml up -d
```

**docker-compose.yml** (Create in root):
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      PINECONE_API_KEY: ${PINECONE_API_KEY}
    volumes:
      - ./backend/uploads:/app/uploads

  frontend:
    build: ./frontend
    ports:
      - "3000:5173"
    environment:
      VITE_API_URL: http://localhost:8000/api
```

---

## Cloud Deployment

### Google Cloud Run (Backend)

```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login

# Create Dockerfile.prod
# (Create optimized production Docker image)

# Deploy
gcloud run deploy cerevyn-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=sk-xxx,PINECONE_API_KEY=xxx
```

### Vercel (Frontend)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd frontend
vercel --env VITE_API_URL=https://api.cerevyn.com/api
```

---

## Production Checklist

### Security
- [ ] Enable HTTPS/TLS everywhere
- [ ] Add API key validation
- [ ] Implement rate limiting
- [ ] Enable CORS whitelist
- [ ] Add request signing
- [ ] Enable SQL injection prevention
- [ ] Set up WAF rules
- [ ] Enable security headers

### Performance
- [ ] Enable caching (Redis)
- [ ] Enable CDN for static assets
- [ ] Optimize images
- [ ] Enable gzip compression
- [ ] Set up database connection pooling
- [ ] Enable query caching

### Monitoring
- [ ] Set up error tracking (Sentry)
- [ ] Set up logging (ELK/CloudWatch)
- [ ] Set up metrics (Prometheus/DataDog)
- [ ] Set up alerts
- [ ] Set up uptime monitoring
- [ ] Set up performance monitoring

### Data
- [ ] Enable database backups
- [ ] Enable point-in-time recovery
- [ ] Enable encryption at rest
- [ ] Enable audit logging
- [ ] Set up disaster recovery
- [ ] Set up cross-region replication

---

## Environment Variables

### Backend (.env)
```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4
PINECONE_API_KEY=...
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=cerevyn-documents
MAX_FILE_SIZE=52428800
CHUNK_SIZE=500
CHUNK_OVERLAP=100
```

### Frontend (.env.local)
```
VITE_API_URL=http://localhost:8000/api
```

---

## Database Migration

### From JSON to PostgreSQL

```python
# migrate.py
import json
import os
from sqlalchemy import create_engine, Column, String, DateTime, Integer, LargeBinary
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Document(Base):
    __tablename__ = 'documents'
    
    document_id = Column(String, primary_key=True)
    filename = Column(String)
    upload_date = Column(DateTime, default=datetime.utcnow)
    page_count = Column(Integer)
    chunk_count = Column(Integer)
    file_size = Column(Integer)

# Create tables
engine = create_engine('postgresql://user:pass@localhost/cerevyn')
Base.metadata.create_all(engine)

# Migrate data from JSON
with open('documents_metadata.json', 'r') as f:
    docs = json.load(f)

from sqlalchemy.orm import Session
with Session(engine) as session:
    for doc_id, doc_data in docs.items():
        doc = Document(**doc_data)
        session.add(doc)
    session.commit()
```

---

## Scaling Strategy

### Phase 1: Optimize Current Architecture
- Add Redis caching
- Implement database connection pooling
- Enable query result caching
- Add CDN for static assets

### Phase 2: Microservices
- Extract embedding service (separate container)
- Extract PDF processing (separate worker)
- Add message queue (RabbitMQ)
- Implement async job processing

### Phase 3: Enterprise
- Multi-tenancy support
- Advanced RBAC
- Custom embedding models
- Advanced analytics
- API rate limiting (per user)

---

## Monitoring Setup

### Application Performance Monitoring (APM)

```bash
# DataDog
pip install ddtrace
ddtrace-run uvicorn app.main:app

# New Relic
pip install newrelic
newrelic-admin run-program uvicorn app.main:app
```

### Error Tracking

```python
# Sentry
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://xxx@xxx.ingest.sentry.io/xxx",
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
)
```

### Logging

```python
# Structured logging
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger()
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)

logger.info("Document uploaded", extra={
    "document_id": doc_id,
    "filename": filename,
    "page_count": page_count
})
```

---

## CI/CD Pipeline

### GitHub Actions (.github/workflows/deploy.yml)

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run backend tests
        run: cd backend && pytest
      - name: Run frontend tests
        run: cd frontend && npm test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy backend to Cloud Run
        run: |
          gcloud run deploy cerevyn-backend \
            --source ./backend \
            --set-env-vars OPENAI_API_KEY=${{ secrets.OPENAI_API_KEY }}
      - name: Deploy frontend to Vercel
        run: cd frontend && vercel --prod --token ${{ secrets.VERCEL_TOKEN }}
```

---

## Health Checks

### Backend
```
GET /health
Response: { "status": "healthy", "service": "Cerevyn API" }
```

### Monitoring
```python
from fastapi.responses import JSONResponse

@app.get("/health")
async def health_check():
    # Check database connection
    # Check Vector DB connection
    # Check API quotas
    return JSONResponse({
        "status": "healthy",
        "checks": {
            "database": "ok",
            "vector_db": "ok",
            "api_quota": "ok"
        }
    })
```

---

## Backup Strategy

### Automated Backups
```bash
# Daily backup to S3
0 2 * * * /scripts/backup_to_s3.sh

# Weekly backup to Google Cloud
0 3 * * 0 /scripts/backup_to_gcs.sh

# Monthly archive to Glacier
0 4 1 * * /scripts/archive_to_glacier.sh
```

### Disaster Recovery
```bash
# Restore from backup
./restore_from_backup.sh backup-2025-01-20.tar.gz

# Verify integrity
./verify_backup.sh backup-2025-01-20.tar.gz
```

---

## Cost Optimization

### Estimated Monthly Costs (Production)
```
OpenAI API:
  - Embeddings: $10-50 (1M-5M tokens)
  - Chat: $50-200 (queries)
  
Pinecone:
  - Vector DB: $20-100 (storage + queries)
  
Cloud Services:
  - Google Cloud Run: $10-50
  - Vercel: $20 (Pro)
  - Cloud SQL: $20-100
  
Total: $130-500/month
```

### Cost Reduction
- [ ] Use batch embeddings
- [ ] Cache query results
- [ ] Use cheaper embedding models (Cohere, Hugging Face)
- [ ] Implement request deduplication
- [ ] Use spot instances for non-critical tasks

---

## Support & Troubleshooting

### Common Issues

**Pinecone Connection Failed**
```python
# Check credentials
from pinecone import Pinecone
pc = Pinecone(api_key="...")
index = pc.Index("cerevyn-documents")
index.describe_index_stats()
```

**OpenAI Rate Limit**
```python
# Implement exponential backoff
import backoff

@backoff.on_exception(backoff.expo, RateLimitError)
def call_openai_api():
    return client.embeddings.create(...)
```

**Vector DB Slow Queries**
```python
# Check index stats
stats = index.describe_index_stats()
print(f"Total vectors: {stats['total_vector_count']}")
print(f"Dimension: {stats['dimension']}")
```

---

## Documentation

- **Setup**: See README.md
- **API**: See docs/API.md
- **Architecture**: See docs/ARCHITECTURE.md
- **Contributing**: See CONTRIBUTING.md (create)

---

## Contact & Support

- 📧 support@cerevyn.ai
- 🐛 GitHub Issues
- 📞 (Future: Support portal)
