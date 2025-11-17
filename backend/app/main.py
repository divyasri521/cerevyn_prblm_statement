"""
FastAPI application factory and configuration
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import documents, chat, admin

def create_app():
    app = FastAPI(
        title="Cerevyn Document Intelligence API",
        description="AI-powered document Q&A system using RAG",
        version="1.0.0"
    )
    
    # CORS configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Update for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
    app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
    app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
    
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "Cerevyn API"}

    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "message": "Cerevyn API - visit /docs for API documentation or /health for status",
            "note": "This endpoint is a simple informational root to avoid 404 on '/'."
        }
    
    return app

app = create_app()
