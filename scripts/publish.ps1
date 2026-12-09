# Build + publish the book to GitHub Pages in one step.
# Usage (from anywhere):  powershell -File scripts\publish.ps1 [-Message "what changed"]
param([string]$Message = "Update book")
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
node scripts\build.mjs
Copy-Item site\index.html docs\index.html -Force
git add -A
git commit -m $Message
git push
Write-Host "Published. GitHub Pages redeploys in ~1 minute."
