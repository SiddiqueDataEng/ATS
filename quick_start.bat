@echo off
:: Quick Start Script - For when Python is already installed
echo ========================================
echo    ATS Quick Start
echo ========================================
echo.

:: Check if virtual environment exists
if exist venv (
    echo ✓ Found existing virtual environment
    call venv\Scripts\activate.bat
    echo ✓ Virtual environment activated
) else (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing packages...
    pip install -r requirements.txt
    python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True)"
)

:: Create directories if they don't exist
if not exist uploads mkdir uploads
if not exist uploads\cvs mkdir uploads\cvs

echo.
echo 🚀 Starting ATS application...
echo 📱 Open your browser to: http://localhost:5000
echo 🛑 Press Ctrl+C to stop
echo.

python app.py