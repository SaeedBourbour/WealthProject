# PowerShell Script for Publishing to GitHub
# Narvest Platform - Publish to GitHub

Write-Host "🚀 Publishing Narvest Platform to GitHub..." -ForegroundColor Green
Write-Host ""

# Check if Git is installed
try {
    $gitVersion = git --version
    Write-Host "✅ Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git is not installed!" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "After installation, restart PowerShell and run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "📋 Step 1: Initializing Git repository..." -ForegroundColor Cyan

# Initialize Git if not already initialized
if (-not (Test-Path .git)) {
    git init
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "✅ Git repository already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "📋 Step 2: Adding remote origin..." -ForegroundColor Cyan

# Remove existing origin if exists
git remote remove origin 2>$null

# Add remote
git remote add origin https://github.com/SaeedBourbour/WealthProject.git
Write-Host "✅ Remote origin added: https://github.com/SaeedBourbour/WealthProject.git" -ForegroundColor Green

Write-Host ""
Write-Host "📋 Step 3: Checking status..." -ForegroundColor Cyan
git status

Write-Host ""
Write-Host "📋 Step 4: Adding all files..." -ForegroundColor Cyan
git add .

Write-Host ""
Write-Host "📋 Step 5: Committing changes..." -ForegroundColor Cyan
$commitMessage = "Initial commit: Narvest Platform - Complete UI/UX System with Dashboard"
git commit -m $commitMessage

Write-Host ""
Write-Host "📋 Step 6: Setting branch to main..." -ForegroundColor Cyan
git branch -M main

Write-Host ""
Write-Host "📋 Step 7: Pushing to GitHub..." -ForegroundColor Cyan
Write-Host "⚠️  You will be asked for GitHub credentials:" -ForegroundColor Yellow
Write-Host "   - Username: Your GitHub username" -ForegroundColor Yellow
Write-Host "   - Password: Use Personal Access Token (not your password)" -ForegroundColor Yellow
Write-Host ""

# Push to GitHub
git push -u origin main

Write-Host ""
Write-Host "✅ Done! Check your repository at:" -ForegroundColor Green
Write-Host "   https://github.com/SaeedBourbour/WealthProject" -ForegroundColor Cyan
Write-Host ""

