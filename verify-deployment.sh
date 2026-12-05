#!/bin/bash
# VisionForge AI - Deployment Verification Script
# This script verifies that all components are running correctly

set -e

RESET='\033[0m'
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'

echo "🔍 VisionForge AI Deployment Verification"
echo "=========================================="
echo ""

FAILED=0

# Check 1: Docker containers running
echo -n "✓ Checking Docker containers... "
if docker-compose ps | grep -q "app" && docker-compose ps | grep -q "postgres"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 2: API Health
echo -n "✓ Checking API health... "
if curl -s http://localhost:8000/api/health | grep -q "ok"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 3: Database Connection
echo -n "✓ Checking database connection... "
if docker-compose exec -T app python -c "from backend.app.core.database import engine; engine.connect()" 2>/dev/null; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 4: Frontend Assets
echo -n "✓ Checking frontend assets... "
if docker-compose exec -T app test -d "/app/frontend/dist"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 5: API Documentation
echo -n "✓ Checking API documentation... "
if curl -s http://localhost:8000/docs | grep -q "openapi"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 6: Dashboard Load
echo -n "✓ Checking dashboard... "
if curl -s http://localhost:8000/ | grep -q "VisionForge"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 7: Available Models
echo -n "✓ Checking available models... "
if curl -s http://localhost:8000/api/models | grep -q "demo"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

# Check 8: Persistent Storage
echo -n "✓ Checking persistent storage... "
if docker-compose exec -T app test -d "/app/data/artifacts"; then
    echo -e "${GREEN}PASS${RESET}"
else
    echo -e "${RED}FAIL${RESET}"
    FAILED=$((FAILED + 1))
fi

echo ""
echo "=========================================="
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All checks passed! Deployment successful.${RESET}"
    echo ""
    echo "📍 Access Points:"
    echo "   • Dashboard: http://localhost:8000"
    echo "   • API Docs: http://localhost:8000/docs"
    echo "   • ReDoc: http://localhost:8000/redoc"
    echo ""
    echo "📚 Documentation:"
    echo "   • User Guide: docs/USER_GUIDE.md"
    echo "   • API Reference: docs/API.md"
    echo "   • Deployment: docs/DEPLOYMENT.md"
    echo ""
    echo "🚀 Ready to benchmark multimodal models!"
    exit 0
else
    echo -e "${RED}❌ $FAILED check(s) failed. Please review the errors above.${RESET}"
    echo ""
    echo "🔧 Troubleshooting:"
    echo "   • Check logs: docker-compose logs -f app"
    echo "   • Restart services: docker-compose restart"
    echo "   • Full restart: docker-compose down && docker-compose up -d"
    exit 1
fi
