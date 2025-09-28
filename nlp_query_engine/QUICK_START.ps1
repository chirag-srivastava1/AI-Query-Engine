# Quick Start Script
param(
    [string]$ProjectPath = "C:\dev\nlp_query_engine"
)

Write-Host "Starting the NLP Query Engine..." -ForegroundColor Yellow

Set-Location $ProjectPath

# Start backend in new window
$backendScript = @"
cd '$ProjectPath\backend'
..\nlp_env\Scripts\Activate.ps1
Write-Host 'Backend starting on http://localhost:8000' -ForegroundColor Green
Write-Host 'Keep this window open while using the application' -ForegroundColor Yellow
python main.py
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

# Wait for backend to start
Start-Sleep -Seconds 5

# Start frontend in new window
$frontendScript = @"
cd '$ProjectPath\frontend'
Write-Host 'Frontend starting on http://localhost:3000' -ForegroundColor Green
Write-Host 'Keep this window open while using the application' -ForegroundColor Yellow
python -m http.server 3000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

# Wait and open browser
Start-Sleep -Seconds 3
Start-Process "http://localhost:3000"

Write-Host @"
================================================================
    NLP QUERY ENGINE STARTED!
================================================================

 Web Interface: http://localhost:3000
 API Backend: http://localhost:8000

 Database Connection String:
postgresql://postgres:nlp_password123@localhost:5432/nlp_query_db

 Sample Queries to Try:
 "How many employees do we have?"
 "Show all employees"
 "List all departments"

 Your NLP Query Engine is ready to use!
"@ -ForegroundColor Green
