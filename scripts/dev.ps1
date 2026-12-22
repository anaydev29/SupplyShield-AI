# Helper script for local SupplyShield AI development on Windows PowerShell
param(
    [Parameter(Position = 0)]
    [ValidateSet("up", "down", "migrate", "seed", "test", "api")]
    [string]$Task = "test"
)

switch ($Task) {
    "up"      { docker compose up -d }
    "down"    { docker compose down }
    "migrate" { alembic -c backend/alembic.ini upgrade head }
    "seed"    { $env:PYTHONPATH = "backend"; python -m app.db.seed }
    "test"    { pytest }
    "api"     { uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000 }
}
