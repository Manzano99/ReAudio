@echo off
pip install -r requirements.txt
pyinstaller --noconsole --onefile --icon=icono.ico --add-data "icono.ico;." --collect-all customtkinter reaudio_app.py
echo.
echo ¡Terminado! Revisa la carpeta "dist" para encontrar el ejecutable.
pause