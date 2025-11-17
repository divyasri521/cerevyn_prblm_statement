#!/usr/bin/env python
"""
ASGI runner using hypercorn - alternative to uvicorn
"""
import sys

def main():
    print("=" * 60)
    print("Cerevyn Backend Server")
    print("=" * 60)
    print("Starting server on http://127.0.0.1:8000")
    print("API Docs: http://127.0.0.1:8000/docs")
    print("Health: http://127.0.0.1:8000/health")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    sys.stdout.flush()
    
    # Use hypercorn instead of uvicorn
    import hypercorn.asyncio
    import asyncio
    from app.main import app
    
    config = hypercorn.Config.from_mapping({
        "bind": ["127.0.0.1:8000"],
        "workers": 1,
    })
    
    asyncio.run(hypercorn.asyncio.serve(app, config))

if __name__ == "__main__":
    main()
