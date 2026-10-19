$ErrorActionPreference = 'Stop'

$paperUpgradeDir = $PSScriptRoot
$draftDir = Join-Path $paperUpgradeDir 'aciids_lncs_draft'
$tectonicPath = Join-Path $paperUpgradeDir 'tools\tectonic.exe'
$sourcePdf = Join-Path $draftDir 'submission_lncs.pdf'
$targetPdf = Join-Path $paperUpgradeDir 'ACIIDS_FINAL_FOR_SUBMISSION.pdf'
$buildLog = Join-Path $draftDir 'submission_lncs.log'

if (-not (Test-Path -LiteralPath $tectonicPath -PathType Leaf)) {
    throw "Tectonic executable not found: $tectonicPath"
}

Push-Location $draftDir
try {
    # Two Tectonic passes for deterministic cross-references and citations
    & $tectonicPath 'submission_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "First Tectonic pass failed with exit code $LASTEXITCODE." }

    & $tectonicPath 'submission_lncs.tex' '--keep-logs'
    if ($LASTEXITCODE -ne 0) { throw "Second Tectonic pass failed with exit code $LASTEXITCODE." }
}
finally {
    Pop-Location
}

if (-not (Test-Path -LiteralPath $sourcePdf -PathType Leaf)) {
    throw "Expected build output was not created: $sourcePdf"
}
if (-not (Test-Path -LiteralPath $buildLog -PathType Leaf)) {
    throw "Expected build log was not created: $buildLog"
}

$logText = Get-Content -LiteralPath $buildLog -Raw
if ($logText -match '(?m)^! LaTeX Error:|Emergency stop|Fatal error') {
    throw "Fatal LaTeX error found in $buildLog"
}
if ($logText -match 'Citation .* undefined|Reference .* undefined|There were undefined references') {
    throw "Unresolved citations or references found in $buildLog"
}

Copy-Item -LiteralPath $sourcePdf -Destination $targetPdf -Force
$syncedPdf = Get-Item -LiteralPath $targetPdf
Write-Output "Submission build and sync complete: $($syncedPdf.FullName) ($($syncedPdf.Length) bytes)"
