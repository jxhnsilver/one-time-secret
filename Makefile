COMPOSE_DEV = docker compose -f docker-compose.yaml -f docker-compose.dev.yaml
COMPOSE_PROD = docker compose -f docker-compose.yaml -f docker-compose.prod.yaml

.PHONY: infra infra-down dev dev-down prod prod-down logs-dev logs-prod

# Start infrastructure services only (for local IDE debugging)
infra:
	$(COMPOSE_DEV) up -d

# Stop infrastructure services
infra-down:
	$(COMPOSE_DEV) down

# Build and start full stack in development mode with live-reload
dev:
	$(COMPOSE_DEV) --profile full up --build -d

# Stop and remove development containers
dev-down:
	$(COMPOSE_DEV) --profile full down

# Build and start full stack in detached production mode
prod:
	$(COMPOSE_PROD) --profile full up -d --build

# Stop and remove production containers
prod-down:
	$(COMPOSE_PROD) --profile full down

# Follow logs for development environment
logs-dev:
	$(COMPOSE_DEV) --profile full logs -f

# Follow logs for production environment
logs-prod:
	$(COMPOSE_PROD) --profile full logs -f
