$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
.\.venv\Scripts\python stress\stress_grpc.py --clients 20 --messages 1 --csv stress\results.csv
