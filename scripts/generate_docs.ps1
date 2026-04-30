$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
doxygen docs\Doxyfile
Write-Host "Documentación generada en docs\html\index.html"
