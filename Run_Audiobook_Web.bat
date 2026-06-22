@echo off
echo ===================================================
echo Iniciando o Audiobook Processor Web App
echo ===================================================
echo O seu navegador sera aberto automaticamente.
echo Mantenha esta janela aberta enquanto usa o sistema.
echo.

start http://127.0.0.1:5000
python src\app.py

pause
