@echo off
echo Starting FastAPI Inference Server...
uvicorn paper_upgrade.app.api:app --host 127.0.0.1 --port 8000 --reload
pause
