"""
Main FastAPI application entry point for AI-Powered Task & Knowledge Management.
Fulfills Requirements 1-8: Auth, RBAC, RAG, and Analytics.
"""
import sys
import os
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

# --- 1. PYDANTIC BRIDGE (Fixes LangChain Compatibility) ---
try:
    import langchain_core.pydantic_v1
except ImportError:
    try:
        import pydantic
        if hasattr(pydantic, 'v1'):
            sys.modules["langchain_core.pydantic_v1"] = pydantic.v1
        else:
            import pydantic.v1 as v1_internal
            sys.modules["langchain_core.pydantic_v1"] = v1_internal
    except (ImportError, AttributeError):
        pass

# Internal Imports
from db.mysql_config import engine, Base, DATABASE_URL 
from api.auth import auth_router
from api.routes import router as rag_router
from api.analytics import router as analytics_router

# --- 2. Lifespan Management (Database Initialization) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """ Handles startup and shutdown logic. """
    print(f"\n--- [STARTUP] Connecting to: {DATABASE_URL} ---")
    try:
        async with engine.begin() as conn:
            # Synchronize SQLAlchemy models with MySQL
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Database tables initialized successfully.")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        # In production, you might not want to raise e here to keep the server alive
    
    yield 
    print("--- [SHUTDOWN] Closing application connections ---")

app = FastAPI(
    title="AI-Powered Task & Knowledge Management System",
    description="Backend supporting RBAC, AI-Search, and Task Analytics.",
    version="1.0.0",
    lifespan=lifespan
)

# --- 3. Middleware (Enable React Frontend Communication) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 4. DEBUGGER: 422 Unprocessable Entity Handler ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Requirement Debugger: Catches schema mismatches between React and FastAPI.
    Prints the exact field and error to the terminal.
    """
    error_body = await request.body()
    print("\n" + "!"*60)
    print("❌ 422 VALIDATION ERROR")
    print(f"URL: {request.url.path}")
    print(f"Body Sent: {error_body.decode()}")
    print(f"Errors: {exc.errors()}")
    print("!"*60 + "\n")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "message": "Schema mismatch. Check terminal for raw body log."
        },
    )

# --- 5. Route Registration ---
app.include_router(auth_router)
app.include_router(rag_router)
app.include_router(analytics_router)

@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "AI-Powered Task & Knowledge Management",
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    # Use reload=True for development to auto-restart on code changes
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)