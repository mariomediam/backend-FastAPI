@echo off
echo 🚀 Iniciando Backend con Arquitectura Hexagonal, CQRS y RabbitMQ+Pika

REM Verificar si Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker no está instalado. Por favor instálalo primero.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose no está instalado. Por favor instálalo primero.
    pause
    exit /b 1
)

REM Crear archivo .env si no existe
if not exist .env (
    echo 📝 Creando archivo .env desde template...
    copy env.example .env
    echo ✅ Archivo .env creado. Puedes editarlo con tus configuraciones.
)

REM Construir y levantar servicios
echo 🏗️ Construyendo y levantando servicios...
docker-compose up --build -d

REM Esperar a que los servicios estén listos
echo ⏳ Esperando a que los servicios estén listos...
timeout /t 10 /nobreak

REM Verificar estado de los servicios
echo 🔍 Verificando estado de los servicios...
docker-compose ps

echo.
echo ✅ Servicios iniciados correctamente!
echo.
echo 📋 Servicios disponibles:
echo    - API: http://localhost:8000
echo    - Docs: http://localhost:8000/docs
echo    - Health: http://localhost:8000/health
echo    - RabbitMQ Management: http://localhost:15672 (guest/guest)
echo.
echo 🧪 Para ejecutar tests:
echo    docker-compose exec app pytest
echo.
echo 📊 Para ver logs:
echo    docker-compose logs -f app
echo.
echo 🛑 Para detener servicios:
echo    docker-compose down
echo.
pause
