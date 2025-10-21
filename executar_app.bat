@echo off
echo Iniciando aplicacao Streamlit...
echo.
echo Navegando para o diretorio do projeto...
cd /d "C:\Users\arthu\OneDrive - Unesp\IC-TCC\Codigo\IC_Faixa_Azul_SP"
echo.
echo Executando aplicacao Streamlit...
echo A aplicacao sera aberta no seu navegador automaticamente.
echo Para parar a aplicacao, pressione Ctrl+C no terminal.
echo.
python -m streamlit run run_app.py
pause
