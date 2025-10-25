@echo off
REM Script rapido para analizar y exportar a Rekordbox

echo.
echo ================================================
echo   SUPERANALYZER - Exportacion a Rekordbox
echo ================================================
echo.

if "%~1"=="" (
    echo Arrastra un archivo FLAC o carpeta sobre este archivo BAT
    echo.
    pause
    exit /b
)

echo Procesando: %~1
echo.

REM Cambiar al directorio donde esta el script
cd /d "%~dp0"

python analyze_for_rekordbox.py "%~1"

if errorlevel 1 (
    echo.
    echo ERROR: Algo salio mal
    echo Asegurate de tener Python y las dependencias instaladas
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================
echo   LISTO PARA IMPORTAR EN REKORDBOX
echo ================================================
echo.
echo Proximos pasos:
echo   1. Abre Rekordbox
echo   2. File - Import - rekordbox xml
echo   3. Selecciona el archivo .rekordbox.xml generado
echo   4. Disfruta tus hot cues automaticos!
echo.
pause

