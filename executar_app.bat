@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtual nao encontrado.
    echo Consulte as instrucoes de instalacao no README.
    exit /b 1
)

echo Iniciando FaixaData...

".venv\Scripts\python.exe" -m streamlit run run_app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false %*

exit /b %ERRORLEVEL%
