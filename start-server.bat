@echo off
REM Start the Tetris HTTP Server
REM This script starts the Python server on port 1984

echo Starting Tetris Server...
echo Server will be available at http://localhost:1984
echo Press Ctrl+C to stop the server
echo.

python server.py

echo.
echo Server stopped.
pause