# Install all Python dependencies
Set-Location $args[0]

Write-Host "Installing Python dependencies..." -ForegroundColor Cyan

# Activate virtual environment
& ".\nlp_env\Scripts\Activate.ps1"

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    Write-Host "Python packages installed!" -ForegroundColor Green
}

Write-Host "Python environment setup completed!" -ForegroundColor Green
