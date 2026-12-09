COMPOSE_DEV = docker compose -f docker-compose.yaml -f docker-compose.dev.yaml
COMPOSE_PROD = docker compose -f docker-compose.yaml -f docker-compose.prod.yaml

.PHONY: infra infra-down logs-infra run prod prod-down logs-prod test test-unit test-integration

# Start infrastructure services only
infra:
	$(COMPOSE_DEV) up -d

# Stop and remove infrastructure containers
infra-down:
	$(COMPOSE_DEV) down

# Follow logs for infrastructure services
logs-infra:
	$(COMPOSE_DEV) logs -f

# Run local FastAPI server with hot-reload
run:
	uvicorn app.main:app --reload

# Build and start full stack in detached production mode
prod:
	$(COMPOSE_PROD) up -d --build

# Stop and remove production containers
prod-down:
	$(COMPOSE_PROD) down

# Follow logs for production environment
logs-prod:
	$(COMPOSE_PROD) logs -f

# Run all tests
test:
	pytest

# Run unit tests only
test-unit:
	pytest tests/unit

# Run integration tests only
test-integration:
	pytest tests/integration