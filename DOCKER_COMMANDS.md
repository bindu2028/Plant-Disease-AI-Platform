# Plant Disease Detection Platform - Docker Commands
# For Windows PowerShell users

# ===========================================
# QUICK START
# ===========================================

# Development (basic services)
# docker-compose up -d postgres redis backend celery-worker

# Production (with nginx)
# docker-compose --profile production up -d

# With monitoring (Flower)
# docker-compose --profile monitoring up -d

# ===========================================
# COMMON COMMANDS
# ===========================================

# Build all images
# docker-compose build

# Start all services
# docker-compose up -d

# View logs
# docker-compose logs -f backend
# docker-compose logs -f celery-worker

# Stop all services
# docker-compose down

# Stop and remove volumes (WARNING: deletes data)
# docker-compose down -v

# Restart a service
# docker-compose restart backend

# Scale Celery workers
# docker-compose up -d --scale celery-worker=3

# ===========================================
# DATABASE COMMANDS
# ===========================================

# Enter PostgreSQL shell
# docker-compose exec postgres psql -U plant_user -d plant_db

# Run migrations
# docker-compose exec backend flask db upgrade

# Create migration
# docker-compose exec backend flask db migrate -m "migration message"

# ===========================================
# DEBUGGING
# ===========================================

# Enter backend container shell
# docker-compose exec backend sh

# Check service health
# docker-compose ps

# View resource usage
# docker stats

# ===========================================
# PRODUCTION DEPLOYMENT
# ===========================================

# 1. Copy .env.example to .env and configure
# 2. Generate SSL certificates in nginx/ssl/
# 3. Run: docker-compose --profile production up -d
# 4. Monitor with: docker-compose --profile monitoring up -d
