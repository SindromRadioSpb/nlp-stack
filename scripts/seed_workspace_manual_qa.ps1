Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Invoke-PythonStep {
    param(
        [Parameter(Mandatory = $true)]
        [string]$StepName,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    Write-Host "[manual-qa-seed] $StepName"
    & python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed: $StepName"
    }
}

$env:DB_DRIVER = "sqlite"
$env:DB_SQLITE_PATH = "var/app.sqlite3"

if ($env:DB_DRIVER -eq "sqlite") {
    $sqlitePath = $env:DB_SQLITE_PATH
    if (Test-Path $sqlitePath) {
        Write-Host "[manual-qa-seed] reset sqlite dev database at $sqlitePath"
        Remove-Item -LiteralPath $sqlitePath -Force
    }
}

Invoke-PythonStep -StepName "alembic upgrade head" -Arguments @("-m", "alembic", "upgrade", "head")
Invoke-PythonStep -StepName "seed workspace manual qa entities" -Arguments @("scripts\\seed_workspace_manual_qa.py")

Write-Host "[manual-qa-seed] completed successfully"
