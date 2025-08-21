#!/bin/bash

# Script de inicio para el proyecto
echo "🚀 Iniciando Backend con Arquitectura Hexagonal, CQRS y RabbitMQ+Pika"

# Verificar si Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instálalo primero."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor instálalo primero."
    exit 1
fi

# Crear archivo .env si no existe
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env desde template..."
    cp env.example .env
    echo "✅ Archivo .env creado. Puedes editarlo con tus configuraciones."
fi

# Construir y levantar servicios
echo "🏗️ Construyendo y levantando servicios..."
docker-compose up --build -d

# Esperar a que los servicios estén listos
echo "⏳ Esperando a que los servicios estén listos..."
sleep 10

# Verificar estado de los servicios
echo "🔍 Verificando estado de los servicios..."
docker-compose ps

echo ""
echo "✅ Servicios iniciados correctamente!"
echo ""
echo "📋 Servicios disponibles:"
echo "   - API: http://localhost:8000"
echo "   - Docs: http://localhost:8000/docs"
echo "   - Health: http://localhost:8000/health"
echo "   - RabbitMQ Management: http://localhost:15672 (guest/guest)"
echo ""
echo "🧪 Para ejecutar tests:"
echo "   docker-compose exec app pytest"
echo ""
echo "📊 Para ver logs:"
echo "   docker-compose logs -f app"
echo ""
echo "🛑 Para detener servicios:"
echo "   docker-compose down"
