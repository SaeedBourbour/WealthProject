@echo off
REM Batch Script for Publishing to GitHub
REM Narvest Platform - Publish to GitHub

echo.
echo ========================================
echo   Publishing Narvest Platform to GitHub
echo ========================================
echo.

REM Check if Git is installed
where git >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Git is not installed!
    echo Please install Git from: https://git-scm.com/download/win
    echo After installation, restart CMD and run this script again.
    pause
    exit /b 1
)

echo [INFO] Git found!
echo.

echo [STEP 1] Initializing Git repository...
if not exist .git (
    git init
    echo [OK] Git repository initialized
) else (
    echo [OK] Git repository already exists
)
echo.

echo [STEP 2] Adding remote origin...
git remote remove origin 2>nul
git remote add origin https://github.com/SaeedBourbour/WealthProject.git
echo [OK] Remote origin added
echo.

echo [STEP 3] Checking status...
git status
echo.

echo [STEP 4] Adding all files...
git add .
echo.

echo [STEP 5] Committing changes...
git commit -m "Initial commit: Narvest Platform - Complete UI/UX System with Dashboard"
echo.

echo [STEP 6] Setting branch to main...
git branch -M main
echo.

echo [STEP 7] Pushing to GitHub...
echo [WARNING] You will be asked for GitHub credentials:
echo    - Username: Your GitHub username
echo    - Password: Use Personal Access Token (not your password)
echo.
git push -u origin main

echo.
echo [SUCCESS] Done! Check your repository at:
echo    https://github.com/SaeedBourbour/WealthProject
echo.
pause

