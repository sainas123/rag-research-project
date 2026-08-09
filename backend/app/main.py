from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database.db import init_db
from .api.endpoints import router as api_router
from .services.bootstrap import ensure_data_initialized

app = FastAPI(
    title="RAG Research & Evaluation System API",
    description="Scientific experimentation framework for evaluating chunk size, Top-K retrieval, and RAG vs. non-RAG baselines.",
    version="1.0.0"
)

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()
    ensure_data_initialized()

app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {
        "status": "online",
        "project": "RAG Research System - IGDTUW",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
