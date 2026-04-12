$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

& .\scripts\seed_workspace_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Workspace manual QA seed failed"
}

python .\scripts\seed_course_admin_manual_qa.py
