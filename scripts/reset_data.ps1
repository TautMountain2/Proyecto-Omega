$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
Remove-Item -Force -ErrorAction SilentlyContinue data\omegatmpro.sqlite3, data\omegatmpro.sqlite3-shm, data\omegatmpro.sqlite3-wal, data\django_unused.sqlite3
Write-Host "Datos locales eliminados."
