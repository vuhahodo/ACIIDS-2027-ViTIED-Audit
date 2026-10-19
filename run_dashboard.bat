@echo off
echo Starting Streamlit Audit Dashboard...
streamlit run paper_upgrade/app/dashboard.py --server.port 8501 --server.headless false
pause
