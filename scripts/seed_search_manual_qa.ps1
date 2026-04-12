$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

& .\scripts\seed_course_admin_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Course/admin manual QA seed failed"
}

python .\scripts\seed_search_manual_qa.py
