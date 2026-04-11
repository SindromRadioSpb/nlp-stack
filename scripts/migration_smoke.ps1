Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Invoke-PythonStep {
    param(
        [Parameter(Mandatory = $true)]
        [string]$StepName,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )
    Write-Host "[migration-smoke] $StepName"
    & python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed: $StepName"
    }
}

$dbPath = "var/alembic-recheck.sqlite3"
$env:DB_DRIVER = "sqlite"
$env:DB_SQLITE_PATH = $dbPath

if (Test-Path $dbPath) {
    Remove-Item -LiteralPath $dbPath -Force
}

Invoke-PythonStep -StepName "fresh upgrade #1" -Arguments @("-m", "alembic", "upgrade", "head")
Invoke-PythonStep -StepName "fresh upgrade #2 (idempotent)" -Arguments @("-m", "alembic", "upgrade", "head")
Invoke-PythonStep -StepName "force dirty state via stamp base" -Arguments @("-m", "alembic", "stamp", "base")

Write-Host "[migration-smoke] dirty upgrade attempt (expected to fail)"
& python -m alembic upgrade head
$dirtyUpgradeExitCode = $LASTEXITCODE
if ($dirtyUpgradeExitCode -eq 0) {
    throw "Dirty upgrade unexpectedly succeeded. Expected failure to validate drift detection."
}

Write-Host "[migration-smoke] dirty drift detected as expected, applying deterministic recovery"
if (Test-Path $dbPath) {
    Remove-Item -LiteralPath $dbPath -Force
}
Invoke-PythonStep -StepName "rebuild after dirty drift" -Arguments @("-m", "alembic", "upgrade", "head")

Write-Host "[migration-smoke] completed successfully"
