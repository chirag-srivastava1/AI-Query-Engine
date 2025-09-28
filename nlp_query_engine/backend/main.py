"""
Main FastAPI application for NLP Query Engine
"""
import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import routes
from api.routes.ingestion import router as ingestion_router
from api.routes.query import router as query_router
from api.routes.schema import router as schema_router

app = FastAPI(
    title="NLP Query Engine",
    description="Natural Language Query System for Employee Data",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingestion_router, prefix="/api", tags=["ingestion"])
app.include_router(query_router, prefix="/api", tags=["query"])
app.include_router(schema_router, prefix="/api", tags=["schema"])

@app.get("/")
async def root():
    return {"message": "NLP Query Engine API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "NLP Query Engine is running"}

@app.on_event("startup")
async def startup_event():
    # Create necessary directories
    os.makedirs("data/uploads", exist_ok=True)
    os.makedirs("data/embeddings", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
