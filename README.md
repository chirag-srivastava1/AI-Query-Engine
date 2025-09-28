 AI Query Engine – Document-Enhanced NLP to SQL

**Version:** 4.0 | **Type:** Full-Stack Web Application | **Tech Stack:** Python, FastAPI, PostgreSQL, JavaScript  

Convert natural language questions into SQL queries and enrich results with insights from uploaded documents

 Features

- Natural Language to SQL: Converts plain English queries to optimized SQL.  
- Document Intelligence: Processes PDF, DOCX, TXT, and CSV to extract semantic insights.  
- Hybrid Data Fusion: Combines structured database data with unstructured document content.  
- Full-Stack Web UI: Responsive interface with multi-panel layout, drag-and-drop uploads, and real-time results.  
- Performance Optimized: Asynchronous query execution, caching, and full-text search.  
- Advanced Analytics: Query history, source attribution, and real-time metrics.  



 Project Structure

AI-Query-Engine/
│
├── backend/ # FastAPI backend
│ ├── main.py # Entry point
│ ├── nlp_engine.py # NLP to SQL processor
│ ├── document_utils.py # Document processing
│ └── models.py # Database models
│
├── frontend/ # Web UI (HTML, CSS, JS)
│ ├── index.html
│ ├── style.css
│ └── app.js
│
├── database/ # PostgreSQL scripts and schema
│ └── init.sql
│
├── requirements.txt # Python dependencies
└── README.md

yaml
Copy code

---

 Setup Instructions

1. Clone the Repository

git clone https://github.com/yourusername/AI-Query-Engine.git
cd AI-Query-Engine
2. Backend Setup (Python & FastAPI)
Create a virtual environment:

bash
Copy code
python -m venv venv
Activate the environment:

Windows:

bash
Copy code
venv\Scripts\activate
Mac/Linux:

bash
Copy code
source venv/bin/activate
Install dependencies:

bash
Copy code
pip install -r requirements.txt
3. Database Setup (PostgreSQL)
Install PostgreSQL (if not already installed).

Create a new database:

sql
Copy code
CREATE DATABASE ai_query_engine;
Execute the initialization script:

bash
Copy code
psql -U your_username -d ai_query_engine -f database/init.sql
Update database credentials in backend/models.py or .env file.

4. Run the Backend
bash
Copy code
uvicorn backend.main:app --reload
Backend will run at: http://127.0.0.1:8000/

5. Frontend Setup
Open frontend/index.html in a web browser.

Ensure the backend URL matches the API endpoints in app.js.

Use the interface to upload documents and input natural language queries.

Usage
Query Studio: Type a natural language query and hit Enter or click Execute.

Document Upload: Drag and drop files (PDF, DOCX, TXT, CSV) for additional context.

Results: View SQL query output, document insights, and source attribution in real time.

Tech Stack
Backend: Python, FastAPI, SQLAlchemy, psycopg2

Frontend: HTML5, CSS3, JavaScript (ES6+), Responsive Design

Database: PostgreSQL (full-text search enabled)

AI/Intelligence: Custom NLP engine, hybrid query processing

Performance
Sub-second average query response (<500ms)

Concurrent multi-user support
