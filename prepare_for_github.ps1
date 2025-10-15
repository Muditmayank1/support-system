<#
Prepare repository for GitHub upload

This script will:
- remove local .env from git staging if accidentally added
- show recommended git commands to commit and push
#>

Write-Host "Checking for .env in repo..."
if (Test-Path .env) {
    Write-Host "Found .env — making sure it's not staged."
    git rm --cached .env -ErrorAction SilentlyContinue
    Write-Host "Removed .env from the index (if it was added)."
}

Write-Host "You should now run the following commands to commit and push:"
Write-Host "git add ."
Write-Host "git commit -m \"Prepare repo for GitHub upload\""
Write-Host "git remote add origin https://github.com/<your-username>/<repo-name>.git  # update this URL"
Write-Host "git branch -M main"
Write-Host "git push -u origin main"

if (-not (Test-Path .git)) {
    Write-Host "Warning: This folder is not a git repository yet. Run 'git init' before pushing."
}

Write-Host "Note: Do NOT commit your .venv or .env. Add secrets in GitHub repository settings."
