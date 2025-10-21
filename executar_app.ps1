Write-Host "Iniciando aplicacao Streamlit..." -ForegroundColor Green
Write-Host ""
Write-Host "Navegando para o diretorio do projeto..." -ForegroundColor Yellow
Set-Location "C:\Users\arthu\OneDrive - Unesp\IC-TCC\Codigo\IC_Faixa_Azul_SP"
Write-Host ""
Write-Host "Executando aplicacao Streamlit..." -ForegroundColor Cyan
Write-Host "A aplicacao sera aberta no seu navegador automaticamente." -ForegroundColor Magenta
Write-Host "Para parar a aplicacao, pressione Ctrl+C no terminal." -ForegroundColor Red
Write-Host ""
python -m streamlit run run_app.py
Write-Host ""
Write-Host "Aplicacao encerrada. Pressione qualquer tecla para sair..." -ForegroundColor Yellow
Read-Host
