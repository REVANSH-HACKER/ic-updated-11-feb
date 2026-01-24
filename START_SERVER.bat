@echo off
echo Starting IC-Chamber Development Server...
echo.
cd /d "C:\Users\dell\Desktop\IC-\main"
echo Server will run at: http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo.
python manage.py runserver
pause
