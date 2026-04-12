Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Invoke-Step {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    Write-Host "[quality-gate] $Name"
    & python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed: $Name"
    }
}

Invoke-Step -Name "ruff check" -Arguments @("-m", "ruff", "check", ".")
Invoke-Step -Name "ruff format --check" -Arguments @("-m", "ruff", "format", "--check", ".")
Invoke-Step -Name "workspace regression suite" -Arguments @(
    "-m",
    "pytest",
    "-q",
    "tests\\integration\\test_api_smoke.py",
    "tests\\integration\\test_uow_repositories_async.py",
    "tests\\integration\\test_course_cohort_api.py",
    "tests\\integration\\test_admin_ops_api.py",
    "tests\\integration\\test_course_admin_workspace.py",
    "tests\\integration\\test_course_assignment_analytics.py",
    "tests\\integration\\test_search_repositories.py",
    "tests\\integration\\test_search_service.py",
    "tests\\integration\\test_search_api.py",
    "tests\\integration\\test_search_workspace_routing.py",
    "tests\\integration\\test_retrieval_trace_visibility.py",
    "tests\\integration\\test_search_nonhappy_paths.py",
    "tests\\integration\\test_evaluation_service.py",
    "tests\\integration\\test_evaluation_api.py",
    "tests\\integration\\test_evaluation_smoke.py",
    "tests\\integration\\test_workspace_continuity.py",
    "tests\\integration\\test_workspace_nonhappy_paths.py",
    "tests\\integration\\test_workspace_operational_panels.py",
    "tests\\integration\\test_workspace_provenance_confidence.py",
    "tests\\integration\\test_governance_regression.py"
)

Write-Host "[quality-gate] migration smoke"
& .\scripts\migration_smoke.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: migration smoke"
}

Write-Host "[quality-gate] manual qa seed"
& .\scripts\seed_workspace_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: manual qa seed"
}

Write-Host "[quality-gate] course/admin manual qa seed"
& .\scripts\seed_course_admin_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: course/admin manual qa seed"
}

Write-Host "[quality-gate] search manual qa seed"
& .\scripts\seed_search_manual_qa.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: search manual qa seed"
}

Invoke-Step -Name "runtime import smoke" -Arguments @(
    "-c",
    "from app.main import app; print(type(app).__name__)"
)

Write-Host "[quality-gate] runtime startup smoke"
& .\scripts\runtime_startup_smoke.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: runtime startup smoke"
}

Write-Host "[quality-gate] evaluation smoke"
& .\scripts\evaluation_smoke.ps1
if ($LASTEXITCODE -ne 0) {
    throw "Step failed: evaluation smoke"
}

Write-Host "[quality-gate] completed successfully"
