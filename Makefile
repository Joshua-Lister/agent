# Makefile for Adaptive Feedback Agent

.PHONY: help setup up down logs clean test

help:
	@echo "Adaptive Feedback Agent - Development Commands"
	@echo ""
	@echo "Available commands:"
	@echo "  make setup        - Initial setup (create .env, install dependencies)"
	@echo "  make up           - Start all services"
	@echo "  make up-local     - Start with local LLM (Ollama)"
	@echo "  make down         - Stop all services"
	@echo "  make restart      - Restart all services"
	@echo "  make logs         - View logs from all services"
	@echo "  make logs-backend - View backend logs only"
	@echo "  make clean        - Remove containers and volumes"
	@echo "  make db-shell     - Open PostgreSQL shell"
	@echo "  make backend-shell - Open backend container shell"
	@echo "  make test         - Run tests"
	@echo ""

setup:
	@echo "Setting up Adaptive Feedback Agent..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "Created .env file. Please update it with your API keys."; \
	fi
	@echo "Setup complete!"

up:
	@echo "Starting Adaptive Feedback Agent..."
	docker-compose up -d
	@echo "Services started! Backend available at http://localhost:8000"
	@echo "API Documentation: http://localhost:8000/docs"

up-local:
	@echo "Starting with local LLM (Ollama)..."
	docker-compose --profile local-llm up -d
	@echo "Services started with Ollama!"
	@echo "Backend: http://localhost:8000"
	@echo "Ollama: http://localhost:11434"

down:
	@echo "Stopping services..."
	docker-compose down

restart:
	@echo "Restarting services..."
	docker-compose restart

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

clean:
	@echo "Removing containers and volumes..."
	docker-compose down -v
	@echo "Clean complete!"

db-shell:
	docker-compose exec db psql -U feedbackagent -d feedbackagent_db

backend-shell:
	docker-compose exec backend /bin/bash

test:
	@echo "Running tests..."
	docker-compose exec backend pytest

build:
	@echo "Building containers..."
	docker-compose build

rebuild:
	@echo "Rebuilding containers..."
	docker-compose build --no-cache
