@echo off
setlocal
echo ========================================================
echo Building TCR-Rank Springer LNCS Paper Draft with Tectonic
echo ========================================================
set TECTONIC=d:\HocTap\NCKH_2026\RIVF\paper_upgrade\tools\tectonic.exe
set DRAFT_DIR=d:\HocTap\NCKH_2026\RIVF\paper_upgrade\tcr_rank_lncs_draft

"%TECTONIC%" "%DRAFT_DIR%\main_tcr_rank.tex" --outdir "%DRAFT_DIR%"
if %ERRORLEVEL% equ 0 (
    echo [SUCCESS] Compiled successfully to %DRAFT_DIR%\main_tcr_rank.pdf
) else (
    echo [ERROR] Compilation failed.
)
pause
