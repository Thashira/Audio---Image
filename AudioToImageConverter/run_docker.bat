@echo off
echo Building Docker Image...
docker build -t audio-image-converter .

echo.
echo =====================================================================
echo To run this GUI application via Docker on Windows, you MUST have an
echo X-Server running (like VcXsrv, Xming, or MobaXterm).
echo.
echo If using VcXsrv (XLaunch):
echo 1. Launch XLaunch
echo 2. Select "Multiple windows"
echo 3. Select "Start no client"
echo 4. IMPORTANT: Check "Disable access control"
echo 5. Finish and leave it running in the background.
echo =====================================================================
echo.

IF "%DISPLAY%"=="" (
    echo [WARNING] The DISPLAY environment variable is not set.
    echo Assuming default X-Server on localhost:0.0
    set DISPLAY=host.docker.internal:0.0
) ELSE (
    echo Using custom DISPLAY variable: %DISPLAY%
)

echo Starting Audio to Image Converter in Docker...
echo Note: Any files you save will be lost when the container closes unless
echo you map a volume. We map your current folder (/app/data) so you can 
echo access the saved files.
echo.

if not exist "%cd%\data" mkdir "%cd%\data"

docker run -it --rm ^
  --name audio-to-image-app ^
  --env DISPLAY=%DISPLAY% ^
  -v "%cd%\data:/app/data" ^
  audio-image-converter

pause
