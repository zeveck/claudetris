@echo off
REM Stop the Tetris HTTP Server
REM This script finds and terminates any Python processes running server.py

echo Stopping Tetris Server...

REM Find and kill any Python process running server.py
for /f "tokens=2" %%i in ('tasklist /FI "IMAGENAME eq python.exe" /FO CSV ^| findstr /C:"server.py"') do (
    echo Found server process with PID %%i
    taskkill /PID %%i /F
)

REM Alternative method: Kill by port if the above doesn't work
echo Checking for processes using port 1984...
for /f "tokens=5" %%i in ('netstat -ano ^| findstr :1984') do (
    if not "%%i"=="0" (
        echo Killing process %%i using port 1984
        taskkill /PID %%i /F 2>nul
    )
)

echo Server stop command completed.
echo If the server was running, it should now be stopped.
pause