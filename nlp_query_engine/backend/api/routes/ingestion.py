# # Data ingestion routes
# from fastapi import APIRouter, HTTPException, UploadFile, File
# from typing import List
# import uuid
# import os

# router = APIRouter()

# @router.post("/ingest/database")
# async def connect_database(connection_data: dict):
#     """Connect to database and discover schema"""
#     try:
#         connection_string = connection_data.get("connection_string")
        
#         # Basic connection test
#         from sqlalchemy import create_engine, text, inspect
#         engine = create_engine(connection_string)
        
#         with engine.connect() as conn:
#             conn.execute(text("SELECT 1"))
            
#         # Get table information
#         inspector = inspect(engine)
#         table_names = inspector.get_table_names()
        
#         return {
#             "success": True,
#             "message": "Connected successfully",
#             "tables_count": len(table_names),
#             "tables": table_names
#         }
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# @router.post("/test-connection")
# async def test_connection(connection_data: dict):
#     """Test database connection"""
#     try:
#         connection_string = connection_data.get("connection_string")
        
#         from sqlalchemy import create_engine, text
#         engine = create_engine(connection_string)
        
#         with engine.connect() as conn:
#             conn.execute(text("SELECT 1"))
            
#         return {"success": True, "message": "Connection successful"}
#     except Exception as e:
#         return {"success": False, "message": str(e)}


# Enhanced Document Upload System - Backend Implementation

from fastapi import APIRouter, HTTPException, UploadFile, File, BackgroundTasks
from typing import List, Dict, Any, Optional
import uuid
import os
import asyncio
import time
from datetime import datetime
from pathlib import Path
import hashlib
import json
from sqlalchemy import create_engine, text, MetaData, Table, Column, String, DateTime, Integer, Text, Boolean, inspect
from sqlalchemy.exc import SQLAlchemyError
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory storage for upload jobs (in production, use Redis or database)
upload_jobs = {}
processed_documents = {}

# Supported file types and their processors
SUPPORTED_EXTENSIONS = {
    '.txt': 'text/plain',
    '.pdf': 'application/pdf',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.csv': 'text/csv'
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Database setup for document metadata
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:nlp_password123@localhost:5432/nlp_query_db")

def init_document_tables():
    """Initialize document-related tables in the database"""
    try:
        engine = create_engine(DATABASE_URL)
        metadata = MetaData()
        
        # Document metadata table
        documents_table = Table(
            'documents', metadata,
            Column('id', String, primary_key=True),
            Column('filename', String, nullable=False),
            Column('original_filename', String, nullable=False),
            Column('file_type', String, nullable=False),
            Column('file_size', Integer, nullable=False),
            Column('file_hash', String, nullable=False),
            Column('upload_time', DateTime, default=datetime.utcnow),
            Column('processing_status', String, default='pending'),
            Column('content_preview', Text),
            Column('chunks_created', Integer, default=0),
            Column('metadata_json', Text),
            Column('is_active', Boolean, default=True)
        )
        
        # Document chunks table (for semantic search)
        chunks_table = Table(
            'document_chunks', metadata,
            Column('id', String, primary_key=True),
            Column('document_id', String, nullable=False),
            Column('chunk_index', Integer, nullable=False),
            Column('content', Text, nullable=False),
            Column('content_length', Integer, nullable=False),
            Column('chunk_type', String, default='text'),
            Column('metadata_json', Text),
            Column('created_at', DateTime, default=datetime.utcnow)
        )
        
        # Create tables
        metadata.create_all(engine)
        logger.info("Document tables initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize document tables: {e}")

class DocumentProcessor:
    """Document processing class with support for multiple file types"""
    
    def __init__(self):
        self.chunk_size = 1000  # Characters per chunk
        self.chunk_overlap = 200  # Overlap between chunks
    
    async def process_text_file(self, file_path: str) -> Dict[str, Any]:
        """Process plain text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Create chunks
            chunks = self.create_text_chunks(content)
            
            return {
                'content': content,
                'chunks': chunks,
                'word_count': len(content.split()),
                'char_count': len(content),
                'processing_method': 'text'
            }
        except Exception as e:
            logger.error(f"Text processing error: {e}")
            raise
    
    async def process_pdf_file(self, file_path: str) -> Dict[str, Any]:
        """Process PDF files (placeholder - would use PyPDF2 or pdfplumber in production)"""
        try:
            # In production, use: import PyPDF2 or pdfplumber
            # For demo, simulate PDF processing
            content = f"[PDF Content from {os.path.basename(file_path)}] - PDF processing not implemented in demo"
            chunks = self.create_text_chunks(content)
            
            return {
                'content': content,
                'chunks': chunks,
                'word_count': len(content.split()),
                'char_count': len(content),
                'processing_method': 'pdf_simulation'
            }
        except Exception as e:
            logger.error(f"PDF processing error: {e}")
            raise
    
    async def process_docx_file(self, file_path: str) -> Dict[str, Any]:
        """Process DOCX files (placeholder - would use python-docx in production)"""
        try:
            # In production, use: from docx import Document
            content = f"[DOCX Content from {os.path.basename(file_path)}] - DOCX processing not implemented in demo"
            chunks = self.create_text_chunks(content)
            
            return {
                'content': content,
                'chunks': chunks,
                'word_count': len(content.split()),
                'char_count': len(content),
                'processing_method': 'docx_simulation'
            }
        except Exception as e:
            logger.error(f"DOCX processing error: {e}")
            raise
    
    async def process_csv_file(self, file_path: str) -> Dict[str, Any]:
        """Process CSV files"""
        try:
            import csv
            rows = []
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            # Convert to readable text format
            content = "CSV Data Summary:\\n"
            content += f"Total Rows: {len(rows)}\\n"
            
            if rows:
                content += f"Columns: {', '.join(rows[0].keys())}\\n\\n"
                # Sample first few rows
                for i, row in enumerate(rows[:5]):
                    content += f"Row {i+1}: {json.dumps(row, indent=2)}\\n"
                
                if len(rows) > 5:
                    content += f"... and {len(rows)-5} more rows\\n"
            
            chunks = self.create_text_chunks(content)
            
            return {
                'content': content,
                'chunks': chunks,
                'row_count': len(rows),
                'columns': list(rows[0].keys()) if rows else [],
                'processing_method': 'csv'
            }
        except Exception as e:
            logger.error(f"CSV processing error: {e}")
            raise
    
    def create_text_chunks(self, text: str) -> List[Dict[str, Any]]:
        """Split text into overlapping chunks for better semantic search"""
        if len(text) <= self.chunk_size:
            return [{
                'index': 0,
                'content': text,
                'start_char': 0,
                'end_char': len(text)
            }]
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at word boundaries
            if end < len(text):
                # Find the last space within the chunk
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    'index': chunk_index,
                    'content': chunk_text,
                    'start_char': start,
                    'end_char': end
                })
                chunk_index += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start < 0:
                break
        
        return chunks

# Initialize processor
doc_processor = DocumentProcessor()

@router.post("/upload-documents")
async def upload_documents(background_tasks: BackgroundTasks, files: List[UploadFile] = File(...)):
    """Upload and process multiple documents"""
    job_id = str(uuid.uuid4())
    
    # Validate files
    validated_files = []
    for file in files:
        # Check file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type: {file_ext}. Supported: {list(SUPPORTED_EXTENSIONS.keys())}"
            )
        
        # Check file size (this is an approximation)
        file_size = 0
        content = await file.read()
        file_size = len(content)
        await file.seek(0)  # Reset file pointer
        
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is too large. Maximum size: {MAX_FILE_SIZE/1024/1024}MB"
            )
        
        validated_files.append({
            'file': file,
            'size': file_size,
            'extension': file_ext,
            'content': content
        })
    
    # Initialize upload job
    upload_jobs[job_id] = {
        'job_id': job_id,
        'status': 'processing',
        'total': len(validated_files),
        'processed': 0,
        'current_file': None,
        'results': [],
        'error': None,
        'created_at': datetime.utcnow()
    }
    
    # Process files in background
    background_tasks.add_task(process_documents_background, job_id, validated_files)
    
    return {"job_id": job_id, "message": f"Started processing {len(validated_files)} files"}

async def process_documents_background(job_id: str, files: List[Dict]):
    """Background task to process uploaded documents"""
    job = upload_jobs[job_id]
    
    try:
        # Create upload directory
        upload_dir = Path("uploads") / job_id
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        for i, file_info in enumerate(files):
            file = file_info['file']
            content = file_info['content']
            
            job['current_file'] = file.filename
            
            try:
                # Generate unique filename
                file_hash = hashlib.md5(content).hexdigest()
                unique_filename = f"{file_hash}_{file.filename}"
                file_path = upload_dir / unique_filename
                
                # Save file
                with open(file_path, 'wb') as f:
                    f.write(content)
                
                # Process based on file type
                file_ext = Path(file.filename).suffix.lower()
                
                if file_ext == '.txt':
                    processing_result = await doc_processor.process_text_file(str(file_path))
                elif file_ext == '.pdf':
                    processing_result = await doc_processor.process_pdf_file(str(file_path))
                elif file_ext == '.docx':
                    processing_result = await doc_processor.process_docx_file(str(file_path))
                elif file_ext == '.csv':
                    processing_result = await doc_processor.process_csv_file(str(file_path))
                
                # Store document metadata in database
                await store_document_metadata(
                    document_id=str(uuid.uuid4()),
                    filename=unique_filename,
                    original_filename=file.filename,
                    file_type=file_ext,
                    file_size=file_info['size'],
                    file_hash=file_hash,
                    processing_result=processing_result,
                    file_path=str(file_path)
                )
                
                job['results'].append({
                    'filename': file.filename,
                    'status': 'success',
                    'chunks_created': len(processing_result['chunks']),
                    'content_preview': processing_result['content'][:200] + "..." if len(processing_result['content']) > 200 else processing_result['content']
                })
                
                # Simulate processing time
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error processing file {file.filename}: {e}")
                job['results'].append({
                    'filename': file.filename,
                    'status': 'error',
                    'error': str(e)
                })
            
            job['processed'] = i + 1
        
        job['status'] = 'completed'
        job['current_file'] = None
        
    except Exception as e:
        job['status'] = 'failed'
        job['error'] = str(e)
        logger.error(f"Background processing failed for job {job_id}: {e}")

async def store_document_metadata(document_id: str, filename: str, original_filename: str, 
                                file_type: str, file_size: int, file_hash: str, 
                                processing_result: Dict, file_path: str):
    """Store document metadata and chunks in database"""
    try:
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as conn:
            # Insert document metadata
            document_insert = text("""
                INSERT INTO documents (id, filename, original_filename, file_type, file_size, 
                                     file_hash, processing_status, content_preview, chunks_created, metadata_json)
                VALUES (:id, :filename, :original_filename, :file_type, :file_size, 
                        :file_hash, :processing_status, :content_preview, :chunks_created, :metadata_json)
            """)
            
            conn.execute(document_insert, {
                'id': document_id,
                'filename': filename,
                'original_filename': original_filename,
                'file_type': file_type,
                'file_size': file_size,
                'file_hash': file_hash,
                'processing_status': 'completed',
                'content_preview': processing_result['content'][:500],
                'chunks_created': len(processing_result['chunks']),
                'metadata_json': json.dumps({
                    'word_count': processing_result.get('word_count', 0),
                    'char_count': processing_result.get('char_count', 0),
                    'processing_method': processing_result.get('processing_method', 'unknown'),
                    'file_path': file_path
                })
            })
            
            # Insert chunks
            for chunk in processing_result['chunks']:
                chunk_insert = text("""
                    INSERT INTO document_chunks (id, document_id, chunk_index, content, 
                                               content_length, metadata_json)
                    VALUES (:id, :document_id, :chunk_index, :content, :content_length, :metadata_json)
                """)
                
                conn.execute(chunk_insert, {
                    'id': str(uuid.uuid4()),
                    'document_id': document_id,
                    'chunk_index': chunk['index'],
                    'content': chunk['content'],
                    'content_length': len(chunk['content']),
                    'metadata_json': json.dumps({
                        'start_char': chunk.get('start_char', 0),
                        'end_char': chunk.get('end_char', 0)
                    })
                })
            
            conn.commit()
            
    except Exception as e:
        logger.error(f"Error storing document metadata: {e}")
        raise

@router.get("/upload-status/{job_id}")
async def get_upload_status(job_id: str):
    """Get the status of an upload job"""
    if job_id not in upload_jobs:
        return {"status": "not_found"}
    
    job = upload_jobs[job_id]
    return {
        "status": job["status"],
        "total": job["total"],
        "processed": job["processed"],
        "current_file": job["current_file"],
        "results": job["results"],
        "error": job["error"]
    }

@router.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT id, filename, original_filename, file_type, file_size, 
                       upload_time, processing_status, chunks_created, content_preview
                FROM documents 
                WHERE is_active = true 
                ORDER BY upload_time DESC
            """))
            
            documents = []
            for row in result:
                documents.append({
                    'id': row[0],
                    'filename': row[1],
                    'original_filename': row[2],
                    'file_type': row[3],
                    'file_size': row[4],
                    'upload_time': row[5].isoformat() if row[5] else None,
                    'processing_status': row[6],
                    'chunks_created': row[7],
                    'content_preview': row[8]
                })
            
            return {"documents": documents, "total": len(documents)}
            
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-documents")
async def search_documents(search_data: dict):
    """Search through uploaded documents"""
    query = search_data.get("query", "")
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")
    
    try:
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as conn:
            # Simple text search through chunks
            result = conn.execute(text("""
                SELECT dc.content, dc.chunk_index, d.original_filename, d.file_type
                FROM document_chunks dc
                JOIN documents d ON dc.document_id = d.id
                WHERE LOWER(dc.content) LIKE LOWER(:query)
                ORDER BY dc.document_id, dc.chunk_index
                LIMIT 20
            """), {'query': f'%{query}%'})
            
            matches = []
            for row in result:
                matches.append({
                    'content': row[0],
                    'chunk_index': row[1],
                    'filename': row[2],
                    'file_type': row[3]
                })
            
            return {
                "query": query,
                "matches": matches,
                "total_matches": len(matches)
            }
            
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its chunks"""
    try:
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as conn:
            # Soft delete document
            conn.execute(text("""
                UPDATE documents SET is_active = false WHERE id = :document_id
            """), {'document_id': document_id})
            
            conn.commit()
            
            return {"message": "Document deleted successfully"}
            
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Database connection endpoints (existing functionality)
@router.post("/ingest/database")
async def connect_database(connection_data: dict):
    """Connect to database and discover schema"""
    try:
        connection_string = connection_data.get("connection_string")
        
        # Initialize document tables on first connection
        init_document_tables()
        
        # Basic connection test
        from sqlalchemy import create_engine, text, inspect
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        # Get table information
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        
        return {
            "success": True,
            "message": "Connected successfully",
            "tables_count": len(table_names),
            "tables": table_names
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/test-connection")
async def test_connection(connection_data: dict):
    """Test database connection"""
    try:
        connection_string = connection_data.get("connection_string")
        from sqlalchemy import create_engine, text
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return {"success": True, "message": "Connection successful"}
    
    except Exception as e:
        return {"success": False, "message": str(e)}