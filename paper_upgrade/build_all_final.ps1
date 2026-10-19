$ErrorActionPreference = 'Stop'

$paperUpgradeDir = 'd:\HocTap\NCKH_2026\RIVF\paper_upgrade'
$draftDir = Join-Path $paperUpgradeDir 'aciids_lncs_draft'
$tectonicPath = Join-Path $paperUpgradeDir 'tools\tectonic.exe'

if (-not (Test-Path -LiteralPath $tectonicPath -PathType Leaf)) {
    throw "Tectonic executable not found: $tectonicPath"
}

# ---- Build submission_lncs.tex (2 passes) ----
Write-Host "=== Building submission_lncs.tex ===" -ForegroundColor Cyan
Push-Location $draftDir
try {
    & $tectonicPath 'submission_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "submission_lncs pass 1 failed" }
    & $tectonicPath 'submission_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "submission_lncs pass 2 failed" }
    Write-Host "submission_lncs.pdf built OK" -ForegroundColor Green
} finally { Pop-Location }

# ---- Build main_lncs.tex (2 passes) ----
Write-Host "`n=== Building main_lncs.tex ===" -ForegroundColor Cyan
Push-Location $draftDir
try {
    & $tectonicPath 'main_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "main_lncs pass 1 failed" }
    & $tectonicPath 'main_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "main_lncs pass 2 failed" }
    Write-Host "main_lncs.pdf built OK" -ForegroundColor Green
} finally { Pop-Location }

# ---- Build main_lncs_blind.tex (2 passes) ----
Write-Host "`n=== Building main_lncs_blind.tex ===" -ForegroundColor Cyan
Push-Location $draftDir
try {
    & $tectonicPath 'main_lncs_blind.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "main_lncs_blind pass 1 failed" }
    & $tectonicPath 'main_lncs_blind.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "main_lncs_blind pass 2 failed" }
    Write-Host "main_lncs_blind.pdf built OK" -ForegroundColor Green
} finally { Pop-Location }

# ---- Copy finals ----
$submissionSrc = Join-Path $draftDir 'submission_lncs.pdf'
$submissionDst = Join-Path $paperUpgradeDir 'ACIIDS_FINAL_FOR_SUBMISSION.pdf'
Copy-Item -LiteralPath $submissionSrc -Destination $submissionDst -Force

$mainSrc = Join-Path $draftDir 'main_lncs.pdf'
$mainDst = Join-Path $paperUpgradeDir 'TEAM_REVISION.pdf'
Copy-Item -LiteralPath $mainSrc -Destination $mainDst -Force

# ---- Verify page size ----
Write-Host "`n=== Verifying PDF page sizes ===" -ForegroundColor Cyan
foreach ($pdf in @($submissionDst, $mainDst)) {
    $bytes = [System.IO.File]::ReadAllBytes($pdf)
    $text = [System.Text.Encoding]::ASCII.GetString($bytes)
    $matches = [regex]::Matches($text, '/MediaBox\s*\[([^\]]+)\]')
    $name = Split-Path $pdf -Leaf
    if ($matches.Count -gt 0) {
        $first = $matches[0].Groups[1].Value.Trim()
        Write-Host "$name -> MediaBox [$first] (pages: $($matches.Count))" -ForegroundColor Yellow
        # A4 = 595.276 x 841.89; Letter = 612 x 792
        if ($first -match '595') {
            Write-Host "  -> A4 confirmed" -ForegroundColor Green
        } elseif ($first -match '612') {
            Write-Host "  -> WARNING: Still US Letter!" -ForegroundColor Red
        }
    } else {
        Write-Host "$name -> MediaBox NOT FOUND in raw text" -ForegroundColor Red
    }
}

# ---- Summary ----
Write-Host "`n=== Build Summary ===" -ForegroundColor Cyan
foreach ($f in @($submissionDst, $mainDst)) {
    $info = Get-Item $f
    Write-Host "$($info.Name): $($info.Length) bytes, $($info.LastWriteTime)" -ForegroundColor White
}
Write-Host "`nAll builds complete!" -ForegroundColor Green
