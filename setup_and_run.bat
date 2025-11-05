@echo off
setlocal enabledelayedexpansion

:: ATS System - Complete Setup and Run Script
:: This script will install Python if needed, create virtual environment, install dependencies, and run the app

echo ========================================
echo    AI-Powered ATS Setup Script
echo ========================================
echo.

:: Check if Python is installed
echo [1/8] Checking for Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Python is already installed
    python --version
) else (
    echo ⚠ Python not found. Installing Python...
    goto :install_python
)
goto :check_version

:install_python
echo.
echo [INFO] Downloading and installing Python 3.11...
echo This may take a few minutes...

:: Download Python installer
echo Downloading Python installer...
powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.7/python-3.11.7-amd64.exe' -OutFile 'python_installer.exe'}"

if not exist python_installer.exe (
    echo ❌ Failed to download Python installer
    echo Please download Python manually from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Installing Python (this may take a few minutes)...
python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

:: Wait for installation to complete
timeout /t 30 /nobreak >nul

:: Clean up installer
del python_installer.exe

:: Refresh environment variables
echo Refreshing environment variables...
call refreshenv >nul 2>&1

:: Check if Python is now available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python installation failed or not in PATH
    echo Please restart your command prompt and try again
    pause
    exit /b 1
)

echo ✓ Python installed successfully
python --version

:check_version
echo.
echo [2/8] Verifying Python version...
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Python version: %PYTHON_VERSION%

:: Check if version is 3.7 or higher
for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
    set MAJOR=%%a
    set MINOR=%%b
)

if %MAJOR% lss 3 (
    echo ❌ Python version too old. Need Python 3.7+
    goto :install_python
)
if %MAJOR% equ 3 if %MINOR% lss 7 (
    echo ❌ Python version too old. Need Python 3.7+
    goto :install_python
)

echo ✓ Python version is compatible

echo.
echo [3/8] Checking for pip...
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠ pip not found. Installing pip...
    python -m ensurepip --upgrade
) else (
    echo ✓ pip is available
)

echo.
echo [4/8] Creating virtual environment...
if exist venv (
    echo ✓ Virtual environment already exists
) else (
    echo Creating new virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
)

echo.
echo [5/8] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ❌ Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

echo.
echo [6/8] Upgrading pip in virtual environment...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo ⚠ Warning: Failed to upgrade pip, continuing...
)

echo.
echo [7/8] Installing required packages...
echo This may take several minutes...

:: Install packages one by one to handle potential failures
set PACKAGES=Flask==2.3.3 PyPDF2==3.0.1 python-docx==0.8.11 scikit-learn==1.3.0 nltk==3.8.1 spacy==3.6.1 pandas==2.0.3 numpy==1.24.3 Werkzeug==2.3.7

echo Installing Flask...
python -m pip install Flask==2.3.3
if %errorlevel% neq 0 (
    echo ❌ Failed to install Flask
    goto :error_exit
)

echo Installing PyPDF2...
python -m pip install PyPDF2==3.0.1
if %errorlevel% neq 0 (
    echo ❌ Failed to install PyPDF2
    goto :error_exit
)

echo Installing python-docx...
python -m pip install python-docx==0.8.11
if %errorlevel% neq 0 (
    echo ❌ Failed to install python-docx
    goto :error_exit
)

echo Installing scikit-learn...
python -m pip install scikit-learn==1.3.0
if %errorlevel% neq 0 (
    echo ❌ Failed to install scikit-learn
    goto :error_exit
)

echo Installing NLTK...
python -m pip install nltk==3.8.1
if %errorlevel% neq 0 (
    echo ❌ Failed to install NLTK
    goto :error_exit
)

echo Installing pandas...
python -m pip install pandas==2.0.3
if %errorlevel% neq 0 (
    echo ❌ Failed to install pandas
    goto :error_exit
)

echo Installing numpy...
python -m pip install numpy==1.24.3
if %errorlevel% neq 0 (
    echo ❌ Failed to install numpy
    goto :error_exit
)

echo Installing Werkzeug...
python -m pip install Werkzeug==2.3.7
if %errorlevel% neq 0 (
    echo ❌ Failed to install Werkzeug
    goto :error_exit
)

echo Installing Excel support packages...
python -m pip install openpyxl xlsxwriter
if %errorlevel% neq 0 (
    echo ⚠ Warning: Excel packages failed to install, CSV export will still work
)

echo ✓ All packages installed successfully

echo.
echo [8/8] Downloading NLTK data...
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True); print('✓ NLTK data downloaded')"
if %errorlevel% neq 0 (
    echo ⚠ Warning: NLTK data download failed, will try during runtime
)

echo.
echo Creating upload directories...
if not exist uploads mkdir uploads
if not exist uploads\cvs mkdir uploads\cvs
echo ✓ Upload directories created

echo.
echo ========================================
echo    Setup Complete! Starting ATS...
echo ========================================
echo.
echo 🚀 Starting the ATS application...
echo 📱 The app will be available at: http://localhost:5000
echo 🛑 Press Ctrl+C to stop the server
echo.

:: Start the Flask application
python app.py

goto :end

:error_exit
echo.
echo ❌ Setup failed during package installation
echo Please check your internet connection and try again
echo.
echo You can also try installing packages manually:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Install packages: pip install -r requirements.txt
echo.
pause
exit /b 1

:end
echo.
echo 👋 ATS application stopped
pause