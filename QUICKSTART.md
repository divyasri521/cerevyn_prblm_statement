# Cerevyn - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: 18 or higher
- **API Keys**:
  - OpenAI API Key ([get here](https://platform.openai.com/api-keys))
  - Pinecone API Key ([get here](https://app.pinecone.io))

## 1️⃣ Backend Setup (5 min)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your API keys
# OPENAI_API_KEY=sk-...
# PINECONE_API_KEY=...
```

**Start the backend:**
```bash
uvicorn app.main:app --reload
```

✅ API running at: **http://localhost:8000**
📚 Docs at: **http://localhost:8000/docs**

---

## 2️⃣ Frontend Setup (5 min)

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo 'VITE_API_URL=http://localhost:8000/api' > .env.local

# Start dev server
npm run dev
```

✅ Frontend running at: **http://localhost:5173**

---

## 3️⃣ Try It Out! 🎉

1. Open **http://localhost:5173** in your browser
2. Upload a PDF document
3. Ask a question about it
4. Get an answer with source citations!

---

## Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.10+

# Check dependencies
pip list | grep -E "fastapi|pinecone|openai"

# Check API keys
cat .env
```

### Frontend can't connect to API
```bash
# Check if backend is running
curl http://localhost:8000/health

# Check .env.local
cat .env.local

# Clear cache and restart
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Pinecone authentication failed
```bash
# Verify API key
echo $PINECONE_API_KEY

# Test connection
python -c "from pinecone import Pinecone; pc = Pinecone(api_key='...'); print(pc.list_indexes())"
```

### OpenAI rate limit
Wait a few seconds and try again. Consider upgrading your OpenAI plan for higher limits.

---

## Next Steps

1. **Read the docs**:
   - Full setup: [backend/README.md](backend/README.md)
   - API documentation: [docs/API.md](docs/API.md)
   - Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

2. **Deploy to cloud** (optional):
   - Backend: [Google Cloud Run](https://cloud.google.com/run)
   - Frontend: [Vercel](https://vercel.com)

3. **Customize**:
   - Add authentication
   - Change styling (Tailwind CSS)
   - Add features (chat history, etc.)

---

## Important Notes

⚠️ **API Keys Safety**:
- Never commit `.env` files
- Use environment variables in production
- Rotate keys regularly

⚠️ **Rate Limits**:
- OpenAI: Check your plan limits
- Pinecone: Free tier has limits
- Implement caching for cost savings

⚠️ **File Sizes**:
- Max 50MB per PDF
- Large documents may take time to process
- Use compression for large files

---

## Support

- 📧 Email: support@cerevyn.ai
- 🐛 Issues: [GitHub Issues](https://github.com/cerevyn/cerevyn/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/cerevyn/cerevyn/discussions)

---

**Happy documenting! 📚✨**
