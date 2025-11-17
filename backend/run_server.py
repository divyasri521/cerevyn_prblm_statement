#!/usr/bin/env python
"""
Simple server runner using uvicorn without lifespan
"""
import sys
import uvicorn
from app.main import app

if __name__ == "__main__":
    print("=" * 60)
    print("Cerevyn Backend Server")
    print("=" * 60)
    print("Starting server on http://127.0.0.1:8000")
    print("API Docs: http://127.0.0.1:8000/docs")
    print("Health: http://127.0.0.1:8000/health")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    sys.stdout.flush()
    try:
        # Use uvicorn with reload disabled
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n[DEBUG] Server stopped by user")
        sys.stdout.flush()
    except Exception as e:
        import traceback
        print(f"[DEBUG] Exception: {type(e).__name__}: {e}")
        traceback.print_exc()
        sys.stdout.flush()
