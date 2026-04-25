@echo off
echo Installing backend dependencies...
venv\Scripts\pip.exe install fastapi==0.111.0 uvicorn[standard]==0.29.0 python-multipart==0.0.9 pandas==2.2.2 openai==1.30.1 google-generativeai==0.5.4 groq==0.9.0 pydantic==2.7.1 python-dotenv==1.0.1 aiofiles==23.2.1 httpx==0.27.0 tenacity==8.3.0
echo.
echo Done! Now copy .env.example to .env and add your API key.
pause
