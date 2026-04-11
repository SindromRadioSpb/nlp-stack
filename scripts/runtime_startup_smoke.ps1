Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Write-Host "[runtime-smoke] app startup and health endpoint"
& python -c "from fastapi.testclient import TestClient; from app.main import app; client = TestClient(app); response = client.get('/api/v1/health/'); print(response.status_code); assert response.status_code == 200"
if ($LASTEXITCODE -ne 0) {
    throw "Runtime startup smoke failed."
}

Write-Host "[runtime-smoke] completed successfully"
