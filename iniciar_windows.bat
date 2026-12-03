@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    echo Python nao encontrado. Instale Python 3.10 ou superior e tente novamente.
    pause
    exit /b 1
)
if not exist .venv\Scripts\python.exe (
    py -m venv .venv
    if errorlevel 1 goto erro
)
.venv\Scripts\python.exe -m pip install "Flask>=3.0,<4" "numpy>=1.26,<3"
if errorlevel 1 goto erro
.venv\Scripts\python.exe -m unittest discover -s tests -v
if errorlevel 1 goto erro
start "Canil Cyber - servidor" cmd /k ""%~dp0.venv\Scripts\python.exe" "%~dp0app.py""
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:5000"
exit /b
:erro
echo Nao foi possivel preparar ou testar a aplicacao. Leia a mensagem acima.
pause
exit /b 1
