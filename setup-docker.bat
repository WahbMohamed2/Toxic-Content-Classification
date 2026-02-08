@echo off
REM ToxiGuard Docker Setup Script for Windows
REM This script organizes Docker files into the correct locations

echo.
echo 🐳 Setting up ToxiGuard Docker configuration...
echo.

REM Check if we're in the right directory
if not exist "backend\" (
    echo ❌ Error: backend directory not found
    echo    Please run this script from the Task1 directory
    pause
    exit /b 1
)

if not exist "frontend\" (
    echo ❌ Error: frontend directory not found
    echo    Please run this script from the Task1 directory
    pause
    exit /b 1
)

echo ✅ Directory structure verified
echo.

REM Backend setup
echo 📦 Setting up backend Docker files...

if exist "Dockerfile.backend" (
    copy /Y Dockerfile.backend backend\Dockerfile >nul
    echo   ✓ Copied Dockerfile to backend\
)

if exist ".dockerignore.backend" (
    copy /Y .dockerignore.backend backend\.dockerignore >nul
    echo   ✓ Copied .dockerignore to backend\
)

if exist "requirements.txt" (
    copy /Y requirements.txt backend\requirements.txt >nul
    echo   ✓ Copied requirements.txt to backend\
)

REM Frontend setup
echo.
echo 🎨 Setting up frontend Docker files...

if exist "Dockerfile.frontend" (
    copy /Y Dockerfile.frontend frontend\text-image-sense\Dockerfile >nul
    echo   ✓ Copied Dockerfile to frontend\
)

if exist ".dockerignore.frontend" (
    copy /Y .dockerignore.frontend frontend\text-image-sense\.dockerignore >nul
    echo   ✓ Copied .dockerignore to frontend\
)

if exist "nginx.conf" (
    copy /Y nginx.conf frontend\text-image-sense\nginx.conf >nul
    echo   ✓ Copied nginx.conf to frontend\
)

REM Docker compose
echo.
echo 🚀 Checking docker-compose.yml...
if exist "docker-compose.yml" (
    echo   ✓ docker-compose.yml is in place
) else (
    echo   ⚠️  docker-compose.yml not found
)

REM Create directories
echo.
echo 📁 Creating necessary directories...
if not exist "backend\uploaded_images" mkdir backend\uploaded_images
echo   ✓ Created backend\uploaded_images\

REM Check for BLIP model
if not exist "backend\blip_model" (
    echo.
    echo ⚠️  WARNING: BLIP model not found at backend\blip_model\
    echo    The backend will download it on first run (this may take time^)
)

REM Check frontend .env
echo.
echo 🔧 Checking frontend configuration...
if not exist "frontend\text-image-sense\.env" (
    echo   ⚠️  Creating .env file...
    echo VITE_API_URL=http://localhost:8000 > frontend\text-image-sense\.env
    echo   ✓ Created .env with default configuration
) else (
    echo   ✓ .env file exists
)

REM Summary
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo ✅ Setup complete!
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.
echo 📋 Next steps:
echo.
echo   1. Build the containers:
echo      docker-compose build
echo.
echo   2. Start the application:
echo      docker-compose up -d
echo.
echo   3. View logs:
echo      docker-compose logs -f
echo.
echo   4. Access the application:
echo      Frontend: http://localhost
echo      Backend:  http://localhost:8000
echo.
echo For more information, see DOCKER_README.md
echo.

pause
