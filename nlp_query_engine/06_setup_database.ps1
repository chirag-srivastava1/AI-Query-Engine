# Setup PostgreSQL database
param([string]$Password = "nlp_password123")

Write-Host "Setting up PostgreSQL database..." -ForegroundColor Cyan

$env:PGPASSWORD = $Password
$pgPath = "C:\Program Files\PostgreSQL\15\bin"

# Create database
try {
    & "$pgPath\createdb.exe" -U postgres nlp_query_db 2>$null
    Write-Host "Database created!" -ForegroundColor Green
} catch {
    Write-Host "Database might already exist" -ForegroundColor Yellow
}

# Create sample data
$sampleData = @"
CREATE TABLE IF NOT EXISTS departments (
    dept_id SERIAL PRIMARY KEY,
    dept_name VARCHAR(100) NOT NULL,
    budget DECIMAL(12,2),
    location VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS employees (
    emp_id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    dept_id INTEGER REFERENCES departments(dept_id),
    position VARCHAR(100),
    annual_salary DECIMAL(10,2),
    join_date DATE,
    email VARCHAR(255)
);

INSERT INTO departments (dept_name, budget, location) VALUES
('Engineering', 2000000.00, 'San Francisco'),
('Marketing', 800000.00, 'New York'),
('Sales', 1200000.00, 'Chicago')
ON CONFLICT DO NOTHING;

INSERT INTO employees (full_name, dept_id, position, annual_salary, join_date, email) VALUES
('John Smith', 1, 'Senior Software Engineer', 120000.00, '2022-01-15', 'john.smith@company.com'),
('Sarah Johnson', 1, 'Software Engineer', 95000.00, '2023-03-10', 'sarah.johnson@company.com'),
('Emily Davis', 2, 'Marketing Manager', 85000.00, '2022-06-01', 'emily.davis@company.com')
ON CONFLICT DO NOTHING;
"@

$sqlFile = "$env:TEMP\init_db.sql"
$sampleData | Out-File -FilePath $sqlFile -Encoding UTF8

& "$pgPath\psql.exe" -U postgres -d nlp_query_db -f $sqlFile

Write-Host "Database setup completed!" -ForegroundColor Green
