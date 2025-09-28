# Schema information routes
from fastapi import APIRouter, HTTPException
import os

router = APIRouter()

@router.get("/schema")
async def get_schema():
    """Get database schema information"""
    try:
        from sqlalchemy import create_engine, inspect
        
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            return {"message": "No database connected", "schema": None}
            
        engine = create_engine(database_url)
        inspector = inspect(engine)
        
        tables = []
        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            tables.append({
                "name": table_name,
                "columns": [{"name": col["name"], "type": str(col["type"])} for col in columns]
            })
        
        return {
            "message": "Schema retrieved successfully",
            "schema": {
                "tables": tables,
                "summary": {"total_tables": len(tables)}
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
