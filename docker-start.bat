@echo off
setlocal enabledelayedexpansion

echo DaisySites Docker Quick Start
echo ==============================
echo.

:: Check if Docker is installed
where docker >nul 2>&1
if errorlevel 1 (
    echo Docker is not installed!
    echo Please install Docker from: https://docs.docker.com/get-docker/
    exit /b 1
)

:: Check if Docker Compose is installed
where docker-compose >nul 2>&1
if errorlevel 1 (
    echo Docker Compose is not installed!
    echo Please install Docker Compose from: https://docs.docker.com/compose/install/
    exit /b 1
)

echo Docker is installed
echo Docker Compose is installed
echo.

:: Check if .env exists
if not exist ".env" (
    echo Creating .env file from template...
    copy /Y ".env.docker" ".env" >nul
    echo .env file created
    echo Please edit .env file with your settings if needed
    echo.
)

echo This Docker setup uses an EXISTING PostgreSQL server.
echo It will NOT start a database container.
echo Make sure DB_HOST, DB_PORT, DB_NAME, DB_USER, and DB_PASSWORD
echo in your .env file point to a reachable Postgres instance.
echo.

:: Stop any running containers
echo Stopping any running containers...
docker-compose down >nul 2>&1
echo.

:: Build and start services
echo Building Docker images...
docker-compose build
if errorlevel 1 (
    echo Docker image build failed.
    exit /b 1
)

echo.
echo Starting services...
docker-compose up -d
if errorlevel 1 (
    echo Services failed to start!
    echo Check logs with: docker-compose logs
    exit /b 1
)

echo.
echo Waiting for services to be ready...
timeout /t 10 /nobreak >nul

:: Check if services are running
for /f "tokens=*" %%i in ('docker-compose ps ^| find "Up"') do set HAS_UP=1

if defined HAS_UP (
    echo.
    echo Services are running!
    echo.
    echo ================================================
    echo DaisySites is ready!
    echo ================================================
    echo.
    echo Access your application:
    echo    Website:     http://localhost:8000
    echo    Admin Panel: http://localhost:8000/admin
    echo.
    echo Default admin credentials:
    echo    Username: admin
    echo    Password: admin123
    echo.
    echo View logs:
    echo    docker-compose logs -f
    echo.
    echo Stop services:
    echo    docker-compose down
    echo.
    echo Full documentation:
    echo    See DOCKER_GUIDE.md
    echo ================================================
) else (
    echo.
    echo Services failed to start!
    echo Check logs with: docker-compose logs
    exit /b 1
)

endlocal
exit /b 0