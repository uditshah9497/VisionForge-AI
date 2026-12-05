#!/bin/bash
# VisionForge AI Deployment Script

set -e  # Exit on error

echo "🚀 VisionForge AI Deployment Script"
echo "===================================="

# Check prerequisites
echo "✓ Checking prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "❌ Docker not found. Please install Docker."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose not found. Please install Docker Compose."; exit 1; }

# Configuration
MODE=${1:-local}
COMPOSE_FILE="docker-compose.yml"

if [ "$MODE" = "prod" ]; then
    echo "📦 Production deployment mode"
    # Validate production environment
    if [ ! -f ".env.prod" ]; then
        echo "❌ .env.prod not found. Please create production environment file."
        exit 1
    fi
    export $(cat .env.prod | grep -v '^#' | xargs)
else
    echo "📦 Local development mode"
    if [ ! -f ".env" ]; then
        echo "⚠️  .env not found, copying from .env.example"
        cp .env.example .env
    fi
    export $(cat .env | grep -v '^#' | xargs)
fi

# Build steps
echo ""
echo "📦 Building application..."

# Build frontend
echo "🏗️  Building frontend..."
cd frontend
npm ci
npm run build
cd ..
echo "✓ Frontend built successfully"

# Docker compose build
echo "🐳 Building Docker images..."
docker-compose -f $COMPOSE_FILE build --no-cache
echo "✓ Docker images built successfully"

# Start services
echo ""
echo "🔄 Starting services..."
docker-compose -f $COMPOSE_FILE up -d
echo "✓ Services started"

# Wait for database
echo "⏳ Waiting for database to be ready..."
for i in {1..30}; do
    if docker-compose -f $COMPOSE_FILE exec -T postgres pg_isready -U visionforge > /dev/null 2>&1; then
        echo "✓ Database is ready"
        break
    fi
    echo "  Attempt $i/30..."
    sleep 2
done

# Run migrations
echo "🗄️  Running database migrations..."
docker-compose -f $COMPOSE_FILE exec -T app alembic upgrade head
echo "✓ Migrations completed"

# Health check
echo ""
echo "🏥 Checking health..."
for i in {1..30}; do
    if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
        echo "✓ Application is healthy"
        break
    fi
    echo "  Attempt $i/30..."
    sleep 2
done

# Display info
echo ""
echo "✅ Deployment Complete!"
echo "========================"
echo ""
echo "📍 Access the application at:"
echo "   🌐 http://localhost:8000"
echo ""
echo "📊 API Documentation:"
echo "   📖 http://localhost:8000/docs"
echo ""
echo "🛠️  Common commands:"
echo "   View logs:     docker-compose logs -f app"
echo "   Stop services: docker-compose down"
echo "   Restart:       docker-compose restart"
echo ""

if [ "$MODE" = "prod" ]; then
    echo "⚠️  Production Mode:"
    echo "   - Set up Nginx reverse proxy"
    echo "   - Configure SSL certificate"
    echo "   - Set up backups and monitoring"
    echo "   - See docs/DEPLOYMENT.md for details"
fi

echo ""
echo "Happy benchmarking! 🎯"
