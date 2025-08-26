@echo off
echo 🎵 Hum-to-Music AI - Windows Setup
echo ================================

echo.
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Setup completed! 
echo.
echo Next steps:
echo 1. Place a WAV file with humming in the data\ directory
echo 2. Run: cd backend ^&^& python main.py ..\data\your_file.wav
echo.
echo For FluidSynth installation (higher quality audio):
echo - Install Anaconda/Miniconda
echo - Run: conda install -c conda-forge fluidsynth
echo.
pause
