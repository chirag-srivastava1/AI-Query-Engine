# from fastapi import APIRouter
# from typing import List, Dict, Any
# import time, os
# from sqlalchemy import create_engine, text

# router = APIRouter()

# # ------------------ In-memory metrics ------------------
# STATS = {"total_queries": 0, "avg_latency_ms": 0.0, "last_latency_ms": 0.0, "cache_hits": 0}

# # ------------------ NLP Query Handler ------------------
# async def handle_query(query: str) -> List[Dict[str, Any]]:
#     """
#     Execute SQL based on natural language query.
#     Returns results as list of dictionaries.
#     Returns empty list if query is invalid.
#     """
#     try:
#         database_url = os.getenv("DATABASE_URL") or "postgresql+psycopg2://postgres:nlp_password123@localhost:5432/nlp_query_db"
#         engine = create_engine(database_url)
#         q = query.lower().strip()

#         # Normalize query
#         q_norm = q.replace("how many", "count").replace("total number of", "count").replace("show me", "list")

#         sql = None

#         # ---------------- Query patterns ----------------
#         if ("count" in q_norm or "how many" in q) and ("employee" in q_norm or "employees" in q):
#             sql = "SELECT COUNT(*) AS employees FROM employees"

#         elif ("employee" in q_norm or "employees" in q_norm) and ("list" in q_norm or "all" in q_norm or "show" in q_norm):
#             sql = "SELECT emp_id, full_name, position, annual_salary, join_date FROM employees ORDER BY emp_id"

#         elif "department" in q_norm and ("list" in q_norm or "all" in q_norm or "show" in q_norm):
#             sql = "SELECT dept_id, dept_name, location, budget FROM departments ORDER BY dept_id"

#         elif "average" in q_norm and "salary" in q_norm and "department" in q_norm:
#             sql = """
#                 SELECT d.dept_name,
#                        ROUND(AVG(e.annual_salary), 2) AS avg_salary
#                 FROM employees e
#                 JOIN departments d ON e.dept_id = d.dept_id
#                 GROUP BY d.dept_name
#                 ORDER BY d.dept_name
#             """

#         elif "salary" in q_norm and "average" in q_norm:
#             sql = "SELECT ROUND(AVG(annual_salary), 2) AS avg_salary FROM employees"

#         elif "highest" in q_norm and "salary" in q_norm:
#             sql = "SELECT full_name, position, annual_salary FROM employees ORDER BY annual_salary DESC LIMIT 1"

#         elif "lowest" in q_norm and "salary" in q_norm:
#             sql = "SELECT full_name, position, annual_salary FROM employees ORDER BY annual_salary ASC LIMIT 1"

#         elif "recent" in q_norm and "join" in q_norm:
#             sql = "SELECT emp_id, full_name, position, join_date FROM employees ORDER BY join_date DESC LIMIT 5"

#         elif "departments" in q_norm and "budget" in q_norm:
#             sql = "SELECT dept_name, budget FROM departments ORDER BY budget DESC"

#         else:
#             # Default fallback: list first 5 employees
#             sql = "SELECT emp_id, full_name, position, annual_salary, join_date FROM employees ORDER BY emp_id LIMIT 5"

#         # ---------------- Execute SQL ----------------
#         with engine.connect() as conn:
#             result = conn.execute(text(sql))
#             columns = result.keys()
#             rows = result.fetchall()
#             return [dict(zip(columns, row)) for row in rows]

#     except Exception as e:
#         print(f"Query execution error: {e}")
#         return []

# # ------------------ Query Endpoint ------------------
# @router.post("/query")
# async def process_query(query_data: dict):
#     try:
#         query = query_data.get("query", "")
#         start_time = time.time()

#         # Execute NLP query
#         results = await handle_query(query)
#         elapsed_ms = round((time.time() - start_time) * 1000, 2)

#         # Update metrics
#         STATS["total_queries"] += 1
#         STATS["last_latency_ms"] = elapsed_ms
#         n = STATS["total_queries"]
#         STATS["avg_latency_ms"] = round(((STATS["avg_latency_ms"] * (n - 1)) + elapsed_ms) / n, 2)

#         # If results empty, mark as invalid query
#         if not results:
#             return {
#                 "success": False,
#                 "error": "Query not recognized or returned no results."
#             }

#         return {
#             "success": True,
#             "data": {
#                 "query_type": "sql",
#                 "results": results,
#                 "total_results": len(results),
#                 "response_time_ms": elapsed_ms,
#                 "cache_hit": False
#             }
#         }

#     except Exception as e:
#         return {"success": False, "error": str(e)}

# # ------------------ Metrics Endpoint ------------------
# @router.get("/metrics")
# async def get_metrics():
#     hit_rate = 0.0
#     if STATS["total_queries"] > 0:
#         hit_rate = round((STATS["cache_hits"] / STATS["total_queries"]) * 100, 2)
#     return {
#         "success": True,
#         "metrics": {
#             "total_queries": STATS["total_queries"],
#             "avg_latency_ms": STATS["avg_latency_ms"],
#             "last_latency_ms": STATS["last_latency_ms"],
#             "cache_hit_rate": hit_rate
#         }
#     }

# WORKING QUERY.PY - Clean Version 
# Replace your entire query.py file with this

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
import time
import os
import re
import logging
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Statistics
STATS = {
    "total_queries": 0,
    "successful_queries": 0,
    "failed_queries": 0,
    "avg_response_time": 0.0,
    "response_times": []
}

class CompleteNLPProcessor:
    """Complete NLP Query Engine with document + database integration"""
    
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", "postgresql://postgres:nlp_password123@localhost:5432/nlp_query_db")
        self.schema_cache = {}
        
    async def process_nlp_query(self, query: str) -> Dict:
        """Main entry point - processes query with full intelligence"""
        
        try:
            query_lower = query.lower().strip()
            logger.info(f"Processing query: {query}")
            
            # Step 1: Try database query
            db_result = await self._execute_database_query(query_lower)
            
            # Step 2: Search documents 
            doc_result = await self._search_documents(query_lower)
            
            # Step 3: Create intelligent response
            final_result = self._create_enhanced_response(query, db_result, doc_result)
            
            return final_result
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "sql_query": "",
                "results": [],
                "total_results": 0,
                "insights": [],
                "sources_used": []
            }
    
    async def _execute_database_query(self, query: str) -> Dict:
        """Execute database query with smart SQL generation"""
        
        try:
            schema = self._get_schema()
            sql_query = self._generate_sql(query, schema)
            
            if not sql_query:
                return {"success": False, "results": [], "error": "No SQL generated"}
            
            logger.info(f"Generated SQL: {sql_query}")
            
            # Execute query
            engine = create_engine(self.database_url)
            with engine.connect() as conn:
                result = conn.execute(text(sql_query))
                columns = list(result.keys())
                rows = result.fetchall()
                
                results = [dict(zip(columns, row)) for row in rows]
                
                return {
                    "success": True,
                    "sql_query": sql_query,
                    "results": results,
                    "count": len(results)
                }
                
        except Exception as e:
            logger.error(f"Database query failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "sql_query": sql_query if 'sql_query' in locals() else "",
                "results": []
            }
    
    async def _search_documents(self, query: str) -> Dict:
        """Search uploaded documents for relevant information"""
        
        try:
            engine = create_engine(self.database_url)
            
            with engine.connect() as conn:
                # Check if document tables exist
                check_query = text("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_name = 'documents'
                    )
                """)
                
                table_exists = conn.execute(check_query).fetchone()[0]
                
                if not table_exists:
                    logger.info("No document tables found")
                    return {"success": False, "matches": [], "insights": []}
                
                # Get search terms
                search_terms = self._get_search_terms(query)
                logger.info(f"Search terms: {search_terms}")
                
                all_matches = []
                
                # Search for each term
                for term in search_terms:
                    search_result = conn.execute(text("""
                        SELECT 
                            dc.content,
                            d.original_filename,
                            dc.chunk_index
                        FROM document_chunks dc
                        JOIN documents d ON dc.document_id = d.id
                        WHERE LOWER(dc.content) LIKE LOWER(:term)
                        AND d.is_active = true
                        ORDER BY d.upload_time DESC, dc.chunk_index
                        LIMIT 10
                    """), {'term': f'%{term}%'})
                    
                    for row in search_result:
                        all_matches.append({
                            'content': row[0],
                            'filename': row[1],
                            'chunk_index': row[2],
                            'search_term': term
                        })
                
                logger.info(f"Found {len(all_matches)} document matches")
                
                # Extract insights from matches
                insights = self._extract_insights(query, all_matches)
                
                return {
                    "success": True,
                    "matches": all_matches,
                    "insights": insights,
                    "count": len(all_matches)
                }
                
        except Exception as e:
            logger.error(f"Document search failed: {e}")
            return {
                "success": False,
                "matches": [],
                "insights": [],
                "error": str(e)
            }
    
    def _get_search_terms(self, query: str) -> List[str]:
        """Extract search terms from query"""
        
        terms = []
        
        # Employee related
        if any(word in query for word in ['employee', 'employees', 'staff', 'worker', 'people']):
            terms.extend(['employee', 'employees', 'staff'])
        
        # Salary related
        if any(word in query for word in ['salary', 'pay', 'wage', 'compensation', 'earning']):
            terms.extend(['salary', 'compensation', 'pay', 'wage'])
        
        # Benefits related
        if any(word in query for word in ['benefit', 'benefits', 'insurance', 'vacation', 'pto', 'healthcare']):
            terms.extend(['benefit', 'benefits', 'insurance', 'vacation', 'healthcare'])
        
        # Department related
        if any(word in query for word in ['department', 'dept', 'division', 'team']):
            terms.extend(['department', 'division', 'engineering', 'sales', 'marketing'])
        
        # Company related
        if any(word in query for word in ['company', 'techcorp', 'organization', 'business']):
            terms.extend(['techcorp', 'company'])
        
        # Remote work related
        if any(word in query for word in ['remote', 'work from home', 'hybrid', 'office']):
            terms.extend(['remote', 'hybrid', 'office'])
        
        # If no specific terms found, use key words
        if not terms:
            words = [w for w in query.split() if len(w) > 3]
            terms.extend(words[:3])
        
        return list(set(terms))[:5]  # Remove duplicates, limit to 5
    
    def _extract_insights(self, query: str, matches: List[Dict]) -> List[str]:
        """Extract meaningful insights from document matches"""
        
        if not matches:
            return []
        
        insights = []
        
        # Combine all content
        all_content = " ".join([match['content'] for match in matches])
        content_lower = all_content.lower()
        
        # Extract employee counts
        if any(word in query for word in ['employee', 'how many', 'total', 'count']):
            employee_info = self._find_employee_counts(all_content)
            if employee_info:
                insights.append(f"Documents mention: {employee_info}")
        
        # Extract salary information
        if any(word in query for word in ['salary', 'pay', 'wage', 'earning']):
            salary_info = self._find_salary_ranges(all_content)
            if salary_info:
                insights.append(f"Salary ranges found: {salary_info}")
        
        # Extract benefits information
        if any(word in query for word in ['benefit', 'benefits', 'insurance', 'vacation']):
            benefits_info = self._find_benefits_info(all_content)
            if benefits_info:
                insights.append(f"Benefits include: {benefits_info}")
        
        # Extract department information
        if any(word in query for word in ['department', 'dept', 'division']):
            dept_info = self._find_departments(content_lower)
            if dept_info:
                insights.append(f"Departments found: {dept_info}")
        
        # Extract remote work info
        if any(word in query for word in ['remote', 'work from home', 'hybrid']):
            remote_info = self._find_remote_work_info(all_content)
            if remote_info:
                insights.append(f"Remote work: {remote_info}")
        
        return insights
    
    def _find_employee_counts(self, content: str) -> str:
        """Find employee count numbers"""
        patterns = [
            r'(\d{1,3}(?:,\d{3})*)\s+(?:total\s+)?employees',
            r'employee\s+base.*?(\d{1,3}(?:,\d{3})*)',
            r'workforce.*?(\d{1,3}(?:,\d{3})*)',
            r'(\d{3,4})\s+employees'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return f"{match.group(1)} total employees"
        return ""
    
    def _find_salary_ranges(self, content: str) -> str:
        """Find salary information"""
        patterns = [
            r'\$(\d{1,3}(?:,\d{3})*)\s*-\s*\$(\d{1,3}(?:,\d{3})*)',
            r'(\d{1,3}(?:,\d{3})*)\s*annually',
            r'average.*?\$(\d{1,3}(?:,\d{3})*)',
            r'engineering.*?\$(\d{1,3}(?:,\d{3})*)'
        ]
        
        ranges = []
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple) and len(match) == 2:
                    ranges.append(f"${match[0]} - ${match[1]}")
                else:
                    ranges.append(f"${match}")
        
        return ", ".join(ranges[:3]) if ranges else ""
    
    def _find_benefits_info(self, content: str) -> str:
        """Find benefits information"""
        benefits = []
        
        # Look for specific benefit patterns
        patterns = [
            (r'(\d+)\s*days?\s+vacation', 'vacation days'),
            (r'(\d+)%\s*(?:match|matching)', '401k match'),
            (r'\$(\d{1,3}(?:,\d{3})*)\s*training', 'training budget'),
            (r'(\d+)\s*weeks?\s*parental', 'parental leave'),
            (r'100%.*?(?:health|medical)', 'full health coverage')
        ]
        
        for pattern, desc in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                if match.groups():
                    benefits.append(f"{match.group(1)} {desc}")
                else:
                    benefits.append(desc)
        
        return ", ".join(benefits[:4]) if benefits else ""
    
    def _find_departments(self, content: str) -> str:
        """Find department names"""
        departments = []
        dept_names = [
            'engineering', 'sales', 'marketing', 'operations',
            'finance', 'hr', 'human resources', 'research',
            'development', 'legal', 'security'
        ]
        
        for dept in dept_names:
            if dept in content:
                departments.append(dept.title())
        
        return ", ".join(list(set(departments))[:5])
    
    def _find_remote_work_info(self, content: str) -> str:
        """Find remote work statistics"""
        patterns = [
            r'(\d+)%.*?remote',
            r'(\d+)%.*?hybrid',
            r'(\d+)\s+employees.*?remote'
        ]
        
        remote_stats = []
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                remote_stats.append(match.group(0))
        
        return ", ".join(remote_stats[:2]) if remote_stats else ""
    
    def _create_enhanced_response(self, query: str, db_result: Dict, doc_result: Dict) -> Dict:
        """Create final response with database + document insights"""
        
        response = {
            "success": True,
            "query": query,
            "sql_query": "",
            "results": [],
            "total_results": 0,
            "sources_used": [],
            "insights": [],
            "response_type": "enhanced"
        }
        
        # Add database results if available
        if db_result.get("success") and db_result.get("results"):
            response["sql_query"] = db_result.get("sql_query", "")
            response["results"] = db_result["results"]
            response["total_results"] = len(db_result["results"])
            response["sources_used"].append("database")
            response["insights"].append(f"Database returned {len(db_result['results'])} records")
        
        # Add document insights if available  
        if doc_result.get("success") and doc_result.get("insights"):
            response["sources_used"].append("documents")
            response["insights"].extend(doc_result["insights"])
            
            # If no database results but we have document insights, show document info
            if not response["results"] and doc_result.get("insights"):
                response["results"] = [{"insight": "See document insights below"}]
                response["total_results"] = 1
        
        # Handle cases with no database results
        elif not db_result.get("success") or not db_result.get("results"):
            if doc_result.get("success") and doc_result.get("insights"):
                response["results"] = [{"document_info": "Information found in documents - see insights"}]
                response["total_results"] = 1
            else:
                response["results"] = []
                response["total_results"] = 0
                response["insights"].append("No matching information found in database or documents")
        
        return response
    
    def _get_schema(self) -> Dict:
        """Get database schema"""
        if self.schema_cache:
            return self.schema_cache
        
        try:
            engine = create_engine(self.database_url)
            inspector = inspect(engine)
            
            schema = {}
            for table_name in inspector.get_table_names():
                columns = {}
                for col in inspector.get_columns(table_name):
                    columns[col['name']] = str(col['type'])
                schema[table_name] = {'columns': columns}
            
            self.schema_cache = schema
            return schema
            
        except Exception as e:
            logger.error(f"Schema discovery failed: {e}")
            return {}
    
    def _generate_sql(self, query: str, schema: Dict) -> str:
        """Generate SQL query"""
        
        if not schema:
            return ""
        
        # Find appropriate table
        main_table = None
        
        # Employee queries
        if any(word in query for word in ['employee', 'staff', 'worker', 'people']):
            for table_name in schema.keys():
                if 'employee' in table_name.lower():
                    main_table = table_name
                    break
        
        # Department queries
        elif any(word in query for word in ['department', 'dept']):
            for table_name in schema.keys():
                if 'department' in table_name.lower():
                    main_table = table_name
                    break
        
        # Default to first table
        if not main_table and schema:
            main_table = list(schema.keys())[0]
        
        if not main_table:
            return ""
        
        columns = schema[main_table]['columns']
        
        # Generate query based on type
        if any(word in query for word in ['how many', 'count', 'total']):
            return f"SELECT COUNT(*) as total FROM {main_table}"
        
        elif any(word in query for word in ['average', 'avg']):
            salary_col = self._find_column(columns, ['salary', 'annual_salary'])
            if salary_col:
                return f"SELECT ROUND(AVG({salary_col}), 2) as average_salary FROM {main_table}"
        
        elif any(word in query for word in ['highest', 'top', 'maximum']):
            key_cols = self._get_display_columns(columns)
            salary_col = self._find_column(columns, ['salary', 'annual_salary'])
            if salary_col:
                return f"SELECT {', '.join(key_cols)} FROM {main_table} ORDER BY {salary_col} DESC LIMIT 5"
            else:
                return f"SELECT {', '.join(key_cols)} FROM {main_table} LIMIT 5"
        
        elif any(word in query for word in ['show', 'list', 'what', 'which']):
            key_cols = self._get_display_columns(columns)
            return f"SELECT {', '.join(key_cols)} FROM {main_table} LIMIT 10"
        
        else:
            key_cols = self._get_display_columns(columns)
            return f"SELECT {', '.join(key_cols)} FROM {main_table} LIMIT 5"
    
    def _find_column(self, columns: Dict, patterns: List[str]) -> Optional[str]:
        """Find column matching patterns"""
        for col_name in columns.keys():
            for pattern in patterns:
                if pattern.lower() in col_name.lower():
                    return col_name
        return None
    
    def _get_display_columns(self, columns: Dict) -> List[str]:
        """Get appropriate columns for display"""
        priority_cols = []
        
        # Priority order
        priorities = ['id', 'name', 'dept_name', 'dept_id', 'full_name', 'salary', 'annual_salary', 'position', 'budget', 'location']
        
        for priority in priorities:
            for col_name in columns.keys():
                if priority in col_name.lower() and col_name not in priority_cols:
                    priority_cols.append(col_name)
                    if len(priority_cols) >= 4:
                        break
            if len(priority_cols) >= 4:
                break
        
        # Fill remaining slots
        for col_name in columns.keys():
            if col_name not in priority_cols:
                priority_cols.append(col_name)
                if len(priority_cols) >= 4:
                    break
        
        return priority_cols[:4] if priority_cols else list(columns.keys())[:4]

# Initialize processor
nlp_processor = CompleteNLPProcessor()

# API Routes
@router.post("/query")
async def process_query(query_data: dict):
    """Enhanced query endpoint with full NLP processing"""
    
    try:
        query = query_data.get("query", "").strip()
        if not query:
            return {"success": False, "error": "Query is required"}
        
        start_time = time.time()
        
        # Process with full NLP intelligence
        result = await nlp_processor.process_nlp_query(query)
        
        # Add response time
        response_time = round((time.time() - start_time) * 1000, 2)
        result["response_time_ms"] = response_time
        
        # Update statistics
        STATS["total_queries"] += 1
        STATS["response_times"].append(response_time)
        
        if result["success"]:
            STATS["successful_queries"] += 1
        else:
            STATS["failed_queries"] += 1
        
        # Calculate average
        if STATS["response_times"]:
            STATS["avg_response_time"] = round(sum(STATS["response_times"]) / len(STATS["response_times"]), 2)
        
        return {
            "success": result["success"],
            "data": result,
            "error": result.get("error")
        }
        
    except Exception as e:
        logger.error(f"Query endpoint error: {e}")
        return {"success": False, "error": str(e)}

@router.get("/metrics")
async def get_metrics():
    """Get query processing metrics"""
    return {"success": True, "metrics": STATS}