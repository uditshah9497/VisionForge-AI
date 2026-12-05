# VisionForge AI - Deployment Guide

## Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker and Docker Compose (optional but recommended)

### Option 1: Local Installation

1. **Clone and Setup**
```bash
git clone <repository>
cd VisionForge
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. **Frontend Setup**
```bash
cd frontend
npm install
npm run build
cd ..
```

3. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your API keys (optional - leave empty for Demo mode)
```

4. **Run Application**
```bash
python run.py
```

Application will start at `http://localhost:8000`

### Option 2: Docker Compose (Recommended)

1. **Build and Run**
```bash
docker-compose up -d
```

2. **Check Status**
```bash
docker-compose ps
docker-compose logs -f app
```

3. **Access Application**
```
http://localhost:8000
```

## Production Deployment

### Prerequisites
- Cloud server (AWS, GCP, Azure, DigitalOcean, etc.)
- PostgreSQL database
- Domain name and SSL certificate
- Docker and Docker Compose installed

### Step 1: Configure Production Environment

Create `.env` file with production settings:

```bash
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Database (use managed PostgreSQL)
DATABASE_URL=postgresql+psycopg2://user:password@db-host:5432/visionforge

# API Keys (optional)
GEMINI_API_KEY=your-key-here
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here

# Directories
ARTIFACTS_DIR=/mnt/data/artifacts
REPORTS_DIR=/mnt/data/reports
```

### Step 2: Deploy with Docker Compose

1. **Copy Files**
```bash
scp docker-compose.yml user@server:/app/
scp .env user@server:/app/
scp Dockerfile user@server:/app/
```

2. **On Server: Build and Deploy**
```bash
cd /app
docker-compose up -d
docker-compose exec app alembic upgrade head  # Run migrations
```

3. **Configure Reverse Proxy (Nginx)**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /data/ {
        alias /app/data/;
        expires 30d;
    }
}
```

### Step 3: Set Up SSL with Let's Encrypt

```bash
sudo certbot certonly --standalone -d your-domain.com
# Then reload nginx
sudo systemctl reload nginx
```

### Step 4: Monitor and Maintain

```bash
# View logs
docker-compose logs -f app

# Check health
curl http://localhost:8000/api/health

# Update application
docker-compose down
git pull origin main
docker-compose up -d
docker-compose exec app alembic upgrade head
```

## Database Migrations

### Initialize Database
```bash
alembic upgrade head
```

### Create New Migration
```bash
alembic revision --autogenerate -m "describe your changes"
alembic upgrade head
```

### Migrate from SQLite to PostgreSQL

1. **Export SQLite data**
```bash
python scripts/migrate_sqlite_to_postgres.py
```

2. **Verify migration**
```bash
# Update DATABASE_URL in .env to PostgreSQL
python -c "from backend.app.core.database import engine; print(engine.execute('SELECT COUNT(*) FROM datasets').scalar())"
```

## Backup & Recovery

### Backup Database
```bash
# PostgreSQL
pg_dump -h localhost -U visionforge visionforge > backup.sql

# Docker backup
docker-compose exec postgres pg_dump -U visionforge visionforge > backup.sql
```

### Backup Artifacts
```bash
tar -czf artifacts_backup.tar.gz data/artifacts/
tar -czf reports_backup.tar.gz data/reports/
```

### Restore
```bash
# Restore database
psql -h localhost -U visionforge visionforge < backup.sql

# Restore artifacts
tar -xzf artifacts_backup.tar.gz
```

## Scaling Considerations

### Horizontal Scaling
1. **Load Balancer**: Use Nginx or cloud provider's load balancer
2. **Multiple App Instances**: Deploy multiple containers behind load balancer
3. **Shared Database**: All instances connect to same PostgreSQL
4. **Shared Storage**: Use S3 or NFS for artifacts/reports

### Performance Optimization
1. **Database Indexing**: Already configured in migrations
2. **Image Caching**: CDN for static artifacts
3. **Connection Pooling**: Configure in SQLAlchemy
4. **API Rate Limiting**: Implement in FastAPI middleware

## Troubleshooting

### App crashes on startup
```bash
docker-compose logs app
# Check DATABASE_URL is correct
# Ensure database is accessible
# Run migrations
```

### High memory usage
```bash
# Check for memory leaks in model adapters
# Implement pagination for large dataset queries
# Configure uvicorn workers
```

### Slow evaluation runs
```bash
# Check model API rate limits
# Implement batch processing
# Use Demo mode for testing
# Monitor network connectivity
```

## Monitoring & Alerts

### Key Metrics to Monitor
- API response times (should be <1s)
- Evaluation run success rate (should be >95%)
- Database query times
- Disk usage (artifacts and reports)
- Model API costs and quotas

### Recommended Tools
- Prometheus + Grafana for metrics
- ELK Stack for logging
- PagerDuty for alerts
- Datadog for APM

## Security Best Practices

1. **Environment Variables**: Never commit `.env` files
2. **API Keys**: Rotate regularly, use secret management
3. **Database**: Enable SSL connections, strong passwords
4. **Network**: Use VPN, firewall rules, security groups
5. **Updates**: Keep dependencies updated
6. **Backups**: Regular encrypted backups to separate location

## Support & Resources

- Documentation: `/docs/`
- API Docs: `http://localhost:8000/docs`
- GitHub Issues: Report bugs and feature requests
- Email: support@visionforge.ai
