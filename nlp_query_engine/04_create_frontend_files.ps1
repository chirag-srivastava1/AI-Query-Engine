# Create frontend files
Set-Location $args[0]

function New-ProjectFile {
    param([string]$Path, [string]$Content)
    $dir = Split-Path -Path $Path -Parent
    if ($dir -and !(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
    $Content | Out-File -FilePath $Path -Encoding UTF8 -Force
    Write-Host "Created: $Path" -ForegroundColor Green
}

Write-Host "Creating frontend files..." -ForegroundColor Cyan

# frontend/public/index.html
$indexHtml = @"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NLP Query Engine</title>
    <link rel="stylesheet" href="../src/styles/main.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>NLP Query Engine</h1>
            <p>Natural Language Query System for Employee Data</p>
        </header>
        
        <nav class="nav-tabs">
            <button class="tab-btn active" onclick="showTab('connect')">Connect Data</button>
            <button class="tab-btn" onclick="showTab('query')">Query Data</button>
            <button class="tab-btn" onclick="showTab('metrics')">Metrics</button>
        </nav>

        <div id="connectTab" class="tab-content active">
            <div class="panel">
                <h3>Database Connection</h3>
                <form id="dbConnectionForm">
                    <input type="text" id="connectionString" 
                           placeholder="postgresql://user:password@localhost:5432/database"
                           value="postgresql://postgres:nlp_password123@localhost:5432/nlp_query_db">
                    <button type="button" onclick="testConnection()">Test Connection</button>
                    <button type="submit">Connect & Analyze</button>
                </form>
                <div id="connectionStatus"></div>
            </div>
        </div>

        <div id="queryTab" class="tab-content">
            <div class="panel">
                <h3>Natural Language Query</h3>
                <textarea id="queryInput" placeholder="Ask a question about your data..."></textarea>
                <button onclick="executeQuery()">Execute Query</button>
                <div id="queryResults"></div>
            </div>
        </div>

        <div id="metricsTab" class="tab-content">
            <div class="panel">
                <h3>Performance Metrics</h3>
                <div id="metrics"></div>
            </div>
        </div>
    </div>

    <script src="../src/app.js"></script>
</body>
</html>
"@

New-ProjectFile -Path "frontend\public\index.html" -Content $indexHtml

# frontend/src/styles/main.css
$mainCss = @"
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: Arial, sans-serif;
  background-color: #f5f5f5;
  color: #333;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2rem;
  border-radius: 10px;
  text-align: center;
  margin-bottom: 2rem;
}

.nav-tabs {
  display: flex;
  margin-bottom: 2rem;
  border-bottom: 1px solid #ddd;
}

.tab-btn {
  background: none;
  border: none;
  padding: 1rem 2rem;
  cursor: pointer;
  border-bottom: 3px solid transparent;
  font-size: 1rem;
}

.tab-btn.active {
  border-bottom-color: #667eea;
  color: #667eea;
}

.tab-content {
  display: none;
}

.tab-content.active {
  display: block;
}

.panel {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

input, textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 5px;
  margin: 10px 0;
  font-size: 16px;
}

textarea {
  height: 120px;
  resize: vertical;
}

button {
  background: #667eea;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 16px;
  margin: 5px;
}

button:hover {
  background: #5a6fd8;
}

.results-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.results-table th,
.results-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

.results-table th {
  background-color: #f8f9fa;
  font-weight: bold;
}
"@

New-ProjectFile -Path "frontend\src\styles\main.css" -Content $mainCss

# frontend/src/app.js
$appJs = @"
let currentTab = 'connect';
let isConnected = false;

function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    document.getElementById(tabName + 'Tab').classList.add('active');
    event.target.classList.add('active');
    currentTab = tabName;
}

document.getElementById('dbConnectionForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const connectionString = document.getElementById('connectionString').value;
    const statusDiv = document.getElementById('connectionStatus');
    
    try {
        statusDiv.textContent = 'Connecting...';
        
        const response = await fetch('http://localhost:8000/api/test-connection', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ connection_string: connectionString })
        });
        
        const result = await response.json();
        
        if (result.success) {
            statusDiv.textContent = 'Connected successfully!';
            statusDiv.style.color = 'green';
            isConnected = true;
        } else {
            statusDiv.textContent = 'Connection failed: ' + result.message;
            statusDiv.style.color = 'red';
        }
    } catch (error) {
        statusDiv.textContent = 'Connection error: ' + error.message;
        statusDiv.style.color = 'red';
    }
});

function testConnection() {
    document.getElementById('dbConnectionForm').dispatchEvent(new Event('submit'));
}

async function executeQuery() {
    if (!isConnected) {
        alert('Please connect to a database first!');
        return;
    }
    
    const query = document.getElementById('queryInput').value.trim();
    const resultsDiv = document.getElementById('queryResults');
    
    if (!query) {
        alert('Please enter a query!');
        return;
    }
    
    try {
        resultsDiv.textContent = 'Executing query...';
        
        const response = await fetch('http://localhost:8000/api/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });
        
        const result = await response.json();
        
        if (result.success && result.data) {
            displayResults(result.data.results);
        } else {
            resultsDiv.textContent = 'Query failed: ' + (result.error || 'Unknown error');
        }
    } catch (error) {
        resultsDiv.textContent = 'Query error: ' + error.message;
    }
}

function displayResults(results) {
    const resultsDiv = document.getElementById('queryResults');
    
    if (!results || results.length === 0) {
        resultsDiv.textContent = 'No results found';
        return;
    }
    
    let html = '<table class="results-table"><thead><tr>';
    
    const columns = Object.keys(results[0]);
    columns.forEach(col => {
        html += '<th>' + col + '</th>';
    });
    html += '</tr></thead><tbody>';
    
    results.forEach(row => {
        html += '<tr>';
        columns.forEach(col => {
            html += '<td>' + (row[col] || '') + '</td>';
        });
        html += '</tr>';
    });
    
    html += '</tbody></table>';
    resultsDiv.innerHTML = html;
}

console.log('NLP Query Engine loaded!');
"@

New-ProjectFile -Path "frontend\src\app.js" -Content $appJs

Write-Host "Frontend files created successfully!" -ForegroundColor Green
