# VisionForge AI - Running the Deployed Application

## ✅ Deployment Complete!

Your VisionForge AI instance is ready. This document explains what's deployed and how to access it.

---

## 🌐 Access Points

### Dashboard
- **URL**: http://localhost:8000 (or http://your-domain.com if deployed to production)
- **Purpose**: Main user interface for managing datasets, running evaluations, and viewing results
- **Features**: Overview, dataset creation, model arena, analytics, reports

### API Documentation
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Purpose**: Complete API reference with live try-it-out functionality

### API Base URL
- **Endpoint**: http://localhost:8000/api
- **Methods**: GET, POST, PUT, DELETE
- **Response Format**: JSON

---

## 🚀 Starting the Application

### If Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f app

# Access dashboard
open http://localhost:8000  # or visit in browser
```

### If Using Local Python

```bash
# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Start the application
python run.py

# Access dashboard
open http://localhost:8000
```

---

## 📊 First Time Usage

### 1. Dashboard Overview
You'll see:
- **Key Metrics**: Total images, questions, datasets, evaluations
- **Category Distribution**: Visual tasks by reasoning type
- **Model Performance**: Average accuracy across evaluations
- **Recent Datasets**: List of benchmark datasets

### 2. Create Your First Dataset
1. Click **"Synthetic Studio"** in left sidebar
2. Fill out the form:
   - **Name**: "My First Benchmark"
   - **Image Count**: 50 (start small)
   - **Difficulty**: Medium
   - **Seed**: 42
3. Click **"Generate Dataset"**
4. Wait 5-15 minutes for generation
5. Check status in "Recent Datasets" panel

### 3. Run an Evaluation
1. Once dataset is "Ready", click **"Model Arena"** in sidebar
2. Select your dataset from dropdown
3. Choose **"Demo"** model (free, offline)
4. Click **"Run Evaluation"**
5. Wait 2-5 minutes for results
6. Click on completed run to see detailed metrics

### 4. View Results
- **Accuracy, Precision, Recall, F1 Score**
- **Per-category performance** (spatial, counting, identification, etc.)
- **Response latency** percentiles
- **Cost effectiveness** analysis
- **Failure mode** categorization

### 5. Generate Report
1. Click **"Certified Reports"** in sidebar
2. Select completed evaluation
3. Choose format: PDF (recommended), JSON, CSV, or Markdown
4. Click download
5. Share or archive the report

---

## ⚙️ Configuration

### API Keys (Optional)

To use real model APIs instead of Demo mode:

1. **Click "Settings"** in sidebar
2. **Scroll to "API Keys"** section
3. **Paste your keys**:
   - OpenAI: https://platform.openai.com/api-keys
   - Google Gemini: https://aistudio.google.com/app/apikey
   - Anthropic: https://console.anthropic.com/
4. **Click "Save Settings"**

**Note**: Leave empty to continue using Demo mode (completely free).

### System Settings

Configure in Settings tab:
- **Demo Mode**: Enable/disable offline simulator
- **Batch Size**: Questions per evaluation (default: 10)
- **Model Timeout**: Max seconds to wait for response (default: 60)

---

## 📈 Available Features

### Dataset Generation
- Parametric 3D scene generation
- Procedural defect variations
- 8-stage automated validation
- Multiple difficulty levels
- Reproducible with seeds

### Model Evaluation
- **OpenAI GPT-4o** (~$0.05-0.10 per question)
- **Google Gemini** (~$0.02-0.05 per question)
- **Anthropic Claude** (~$0.03-0.07 per question)
- **Demo Mode** (Free, offline)

### Analytics
- Accuracy per model
- Accuracy per reasoning category
- Accuracy per difficulty level
- Response latency analysis
- Cost effectiveness metrics
- Failure categorization

### Reports
- **PDF**: Executive summary + detailed analysis (recommended)
- **JSON**: Complete raw data for analysis
- **CSV**: Tabular format for Excel/Sheets
- **Markdown**: Text format for documentation

### Blind Spot Discovery
- Find model weaknesses with adversarial perturbations
- Test robustness on subtle variations
- Compare model sensitivity
- Identify systematic failure modes

---

## 🛠️ Common Tasks

### Generate Multiple Benchmarks
```
1. Synthetic Studio
2. Create first dataset (name, params)
3. Click Generate
4. Repeat with different parameters
5. All appear in Overview after completion
```

### Compare Model Performance
```
1. Create dataset
2. Model Arena → Run GPT-4o (or other model)
3. Wait for completion
4. Model Arena → Run Gemini on same dataset
5. Analytics → View side-by-side comparison
```

### Export Data for Analysis
```
1. Complete evaluation
2. Certified Reports
3. Download JSON (best for analysis)
4. Import to Python/R/Excel for further analysis
```

### Schedule Regular Benchmarking
```
1. Create dataset template with parameters
2. Set up cron job or scheduler:
   - POST /api/datasets/generate (create new)
   - POST /api/evaluations/run (run models)
   - GET /api/reports (get results)
3. Email results or store for trending
```

---

## 🔍 Monitoring

### Check Application Health
```bash
# API health check
curl http://localhost:8000/api/health

# Should return:
# {"status": "ok", "version": "1.0.0", "database": "connected"}
```

### View Application Logs
```bash
# If using Docker
docker-compose logs -f app

# If running locally
# Check application output or run with logging
python run.py --log-level=debug
```

### Monitor Database
```bash
# If using Docker
docker-compose exec postgres psql -U visionforge -d visionforge -c "SELECT COUNT(*) FROM datasets;"

# Check database size
docker-compose exec postgres psql -U visionforge -d visionforge -c "SELECT pg_size_pretty(pg_database_size('visionforge'));"
```

---

## 🆘 Troubleshooting

### "Cannot Connect to localhost:8000"
```bash
# Check if Docker containers are running
docker-compose ps

# If not running, start them
docker-compose up -d

# If already running, check logs
docker-compose logs app

# Wait 30 seconds for startup
sleep 30 && curl http://localhost:8000/api/health
```

### "Database Connection Error"
```bash
# Check database status
docker-compose logs postgres

# Wait for database to be ready (first startup takes 30-60 seconds)
docker-compose exec postgres pg_isready -U visionforge

# Restart database
docker-compose restart postgres
```

### "Frontend Not Loading"
```bash
# Check if frontend build exists
ls frontend/dist/

# If missing, rebuild
cd frontend && npm run build && cd ..

# Restart application
docker-compose restart app
```

### "Evaluation Stuck on 0%"
```bash
# Wait 2-3 minutes for first batch
# Check logs for errors
docker-compose logs -f app | grep -i error

# If still stuck, try restarting
docker-compose restart app

# Try smaller dataset first (max_questions=10)
```

### "API Key Not Working"
```bash
# Verify key is set correctly
# Double-check for extra spaces or characters
# Try Demo mode first (no key needed)
# Check if key has proper permissions from provider
# Check provider rate limits
```

---

## 📊 Sample Data

### Create Demo Evaluation
```bash
# Using curl to create a dataset
curl -X POST http://localhost:8000/api/datasets/generate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Demo Dataset",
    "image_count": 20,
    "components_per_scene": 5,
    "difficulty": "easy",
    "seed": 42
  }'

# Using curl to run evaluation
curl -X POST http://localhost:8000/api/evaluations/run \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "ds_xyz123",
    "model_name": "demo",
    "provider": "demo",
    "max_questions": 20
  }'
```

### View Results via API
```bash
# List all evaluations
curl http://localhost:8000/api/evaluations

# Get specific evaluation
curl http://localhost:8000/api/evaluations/{run_id}

# Get analytics overview
curl http://localhost:8000/api/analytics/overview
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [QUICK_START.md](QUICK_START.md) | 5-minute setup guide |
| [README_PRODUCTION.md](README_PRODUCTION.md) | Full project overview |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | Feature walkthroughs |
| [docs/API.md](docs/API.md) | API reference |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Deployment instructions |
| [Interactive Docs](http://localhost:8000/docs) | Live API documentation |

---

## 🎯 Next Steps

1. **Create Your First Dataset**
   - Synthetic Studio → Generate
   - Takes 5-15 minutes

2. **Run an Evaluation**
   - Model Arena → Select dataset → Run (Demo mode)
   - Takes 2-5 minutes

3. **View Results**
   - See metrics: accuracy, precision, recall, F1
   - Explore per-category and per-difficulty performance

4. **Generate Report**
   - Certified Reports → Download PDF/JSON/CSV
   - Share or archive results

5. **Explore Features**
   - Try different models (if API keys configured)
   - Use Blind Spot Discovery
   - Review Analytics

---

## 🚀 Production Deployment

To deploy to a live server:

1. **See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** for:
   - AWS, GCP, Azure, Digital Ocean setup
   - PostgreSQL configuration
   - SSL/TLS setup
   - Reverse proxy (Nginx)
   - Monitoring and backups

2. **Quick steps**:
   ```bash
   # Copy to server
   scp docker-compose.yml user@server:/app/
   scp .env user@server:/app/
   
   # On server
   cd /app
   docker-compose up -d
   docker-compose exec app alembic upgrade head
   
   # Configure Nginx and SSL (see docs)
   ```

---

## 📞 Support

### Documentation
- User Guide: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- API Docs: [docs/API.md](docs/API.md) or http://localhost:8000/docs
- Deployment: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

### Issues
- Check logs: `docker-compose logs app`
- Review troubleshooting section above
- GitHub Issues for bugs and features

---

## ✅ Verification Checklist

After starting the application:

- [ ] Dashboard loads at http://localhost:8000
- [ ] API docs accessible at http://localhost:8000/docs
- [ ] Can create new dataset in Synthetic Studio
- [ ] Can run evaluation in Model Arena
- [ ] Can view results and metrics
- [ ] Can generate and download report
- [ ] Settings page loads and responds

**All checked?** You're ready to benchmark! 🎉

---

## 🎓 Learning Path

1. **Beginner** (15 minutes)
   - Explore dashboard
   - Create small dataset (20 images)
   - Run evaluation with Demo mode
   - View results

2. **Intermediate** (1 hour)
   - Create multiple datasets
   - Compare models side-by-side
   - Analyze per-category performance
   - Generate PDF report

3. **Advanced** (1-2 hours)
   - Use real APIs (Gemini, OpenAI, Anthropic)
   - Discover blind spots
   - Analyze failure modes
   - Integrate with CI/CD pipeline

4. **Expert** (2+ hours)
   - Deploy to cloud (AWS, GCP, etc.)
   - Set up monitoring
   - Create automation workflows
   - Optimize costs

---

**Happy benchmarking! 🚀**

For questions, check the documentation or reach out for support.

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**Status**: Ready to Use ✅
