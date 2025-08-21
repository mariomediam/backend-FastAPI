.PHONY: help build up down logs shell test test-cov clean lint format

# Variables
DOCKER_COMPOSE = docker-compose
APP_SERVICE = app

help: ## Mostrar esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Construir los contenedores
	$(DOCKER_COMPOSE) build

up: ## Levantar todos los servicios
	$(DOCKER_COMPOSE) up -d

down: ## Detener todos los servicios
	$(DOCKER_COMPOSE) down

logs: ## Ver logs de la aplicación
	$(DOCKER_COMPOSE) logs -f $(APP_SERVICE)

shell: ## Acceder al shell del contenedor de la app
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) bash

test: ## Ejecutar pruebas
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) pytest

test-cov: ## Ejecutar pruebas con cobertura
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) pytest --cov=src --cov-report=html --cov-report=term-missing

clean: ## Limpiar contenedores e imágenes
	$(DOCKER_COMPOSE) down -v --rmi all

lint: ## Ejecutar linting
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) python -m flake8 src tests

format: ## Formatear código
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) python -m black src tests

dev-setup: ## Configuración inicial para desarrollo
	@if [ ! -f .env ]; then cp env.example .env; echo "Archivo .env creado"; fi
	$(DOCKER_COMPOSE) up --build -d
	@echo "Esperando servicios..."
	@sleep 10
	@echo "Servicios listos!"
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"

restart: down up ## Reiniciar servicios

status: ## Ver estado de los servicios
	$(DOCKER_COMPOSE) ps

db-migrate: ## Ejecutar migraciones de base de datos
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) alembic upgrade head

db-revision: ## Crear nueva revisión de base de datos
	$(DOCKER_COMPOSE) exec $(APP_SERVICE) alembic revision --autogenerate -m "$(message)"

worker: ## Ver logs del worker de Pika
	$(DOCKER_COMPOSE) logs -f worker

worker-shell: ## Acceder al shell del worker
	$(DOCKER_COMPOSE) exec worker bash

test-worker: ## Enviar mensajes de prueba al worker
	$(DOCKER_COMPOSE) exec app python scripts/test_worker.py

rabbitmq-ui: ## Abrir RabbitMQ Management UI
	@echo "Abriendo RabbitMQ Management UI en http://localhost:15672"
	@echo "Usuario: guest, Contraseña: guest"
