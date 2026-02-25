# RepoToViralVideo — Makefile for common commands

.PHONY: help install install-all dev dev-web dev-api test lint clean docker-build docker-up docker-down

# Default target
help:
	@echo "RepoToViralVideo - Available Commands"
	@echo "======================================"
	@echo ""
	@echo "Installation:"
	@echo "  make install       - Install Python dependencies only"
	@echo "  make install-all   - Install all dependencies (Python + Node)"
	@echo ""
	@echo "Development:"
	@echo "  make dev           - Run both API and web frontend"
	@echo "  make dev-api       - Run API server only (port 8000)"
	@echo "  make dev-web       - Run web frontend only (port 3000)"
	@echo ""
	@echo "Testing:"
	@echo "  make test          - Run pytest tests"
	@echo "  make test-cov      - Run tests with coverage report"
	@echo "  make lint          - Run linters (ruff)"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  - Build Docker images"
	@echo "  make docker-up     - Start Docker containers"
	@echo "  make docker-down   - Stop Docker containers"
	@echo "  make docker-logs   - Show container logs"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean         - Remove build artifacts and temp files"

# Installation
install:
	pip install -r apps/api/requirements.txt

install-all:
	@echo "Installing Python dependencies..."
	pip install -r apps/api/requirements.txt
	@echo "Installing video dependencies..."
	cd apps/video && npm install
	@echo "Installing web dependencies..."
	cd apps/web && npm install
	@echo "✅ All dependencies installed!"

# Development
dev-api:
	@echo "Starting API server on port 8000..."
	cd apps/api && python server.py

dev-web:
	@echo "Starting web frontend on port 3000..."
	cd apps/web && npm run dev

dev:
	@echo "Starting both API and web servers..."
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"
	@echo "Press Ctrl+C to stop"
	@echo ""
	cd apps/api && python server.py &
	sleep 2
	cd apps/web && npm run dev

# Testing
test:
	pytest tests/ -v

test-cov:
	pytest tests/ --cov=apps/api/pipeline --cov-report=term-missing --cov-report=html:htmlcov
	@echo "Coverage report generated at: htmlcov/index.html"

lint:
	@echo "Running ruff linter..."
	ruff check apps/api/ tests/ || echo "Install ruff: pip install ruff"

type-check:
	@echo "Running mypy type checker..."
	mypy apps/api/ || echo "Install mypy: pip install mypy"

# Docker
docker-build:
	@echo "Building Docker images..."
	docker-compose build

docker-up:
	@echo "Starting Docker containers..."
	docker-compose up -d
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"

docker-down:
	@echo "Stopping Docker containers..."
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-rebuild:
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d

# Cleanup
clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache/ .coverage htmlcov/ logs/ 2>/dev/null || true
	rm -rf apps/video/out/*.mp4 2>/dev/null || true
	rm -rf apps/video/public/audio_viral/*.mp3 2>/dev/null || true
	rm -rf apps/video/public/analysis.json 2>/dev/null || true
	@echo "✅ Clean complete!"

# Generate video from CLI
generate:
	@echo "Usage: make generate REPO_URL=<github-url> [MUSIC=tech] [VOICE=Puck]"
	@echo "Example: make generate REPO_URL=https://github.com/user/repo"
	python generate.py $(REPO_URL) --music=$(or $(MUSIC),tech) --voice=$(or $(VOICE),Puck)
