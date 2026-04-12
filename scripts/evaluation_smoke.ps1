$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

& .\scripts\seed_search_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Search manual QA seed failed"
}

python .\scripts\run_eval_suite.py --suite current_mainline
