# Start AeroQ FastAPI Backend on Windows
Set-Location "$PSScriptRoot\backend"
& ".\.venv\Scripts\python.exe" -m uvicorn aeroq.main:app --reload --host 127.0.0.1 --port 8000
