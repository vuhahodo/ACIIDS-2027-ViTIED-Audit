@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_submission_pdf.ps1"
exit /b %ERRORLEVEL%
