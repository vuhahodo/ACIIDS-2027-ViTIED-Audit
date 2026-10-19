@echo off
setlocal
echo ===================================================
echo   ACIIDS FINAL PDF BUILD (A4 paper size fix)
echo ===================================================
echo.

set TECTONIC=d:\HocTap\NCKH_2026\RIVF\paper_upgrade\tools\tectonic.exe
set DRAFT=d:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft

cd /d "%DRAFT%"

echo [1/6] Building submission_lncs.tex (pass 1)...
"%TECTONIC%" submission_lncs.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo [2/6] Building submission_lncs.tex (pass 2)...
"%TECTONIC%" submission_lncs.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo [3/6] Building main_lncs.tex (pass 1)...
"%TECTONIC%" main_lncs.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo [4/6] Building main_lncs.tex (pass 2)...
"%TECTONIC%" main_lncs.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo [5/6] Building main_lncs_blind.tex (pass 1)...
"%TECTONIC%" main_lncs_blind.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo [6/6] Building main_lncs_blind.tex (pass 2)...
"%TECTONIC%" main_lncs_blind.tex --keep-logs
if %ERRORLEVEL% neq 0 (echo FAILED! & pause & exit /b 1)

echo.
echo Copying final PDFs...
copy /Y submission_lncs.pdf ..\ACIIDS_FINAL_FOR_SUBMISSION.pdf
copy /Y main_lncs.pdf ..\TEAM_REVISION.pdf

echo.
echo ===================================================
echo   ALL BUILDS COMPLETE!
echo   - ACIIDS_FINAL_FOR_SUBMISSION.pdf (submission)
echo   - TEAM_REVISION.pdf (full research master)
echo   - main_lncs_blind.pdf (blind review)
echo ===================================================
echo.
echo Press any key to close...
pause >nul
