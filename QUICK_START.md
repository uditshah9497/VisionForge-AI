# VisionForge AI - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Option 1: Docker Compose (Easiest)

**Requirements**: Docker and Docker Compose

```bash
# 1. Navigate to project directory
cd VisionForge

# 2. Start the application
docker-compose up -d

# 3. Wait for services to be ready (30-60 seconds)
docker-compose logs -f app

# 4. Access dashboard
open http://localhost:8000  # or visit in browser
```

**That's it!** Your VisionForge AI instance is running.

---

### Option 2: Local Python Installation

**Requirements**: Python 3.11+, Node.js 20+

```bash
# 1. Navigate to project
cd VisionForge

# 2. Create Python virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Build frontend
cd frontend
npm install
npm run build
cd ..

# 5. Run application
python run.py

# 6. Access at http://localhost:8000
```

---

## 🎯 First Steps

### 1. Access the Dashboard
- Open `http://localhost:8000` in your browser
- You'll see the Overview with key metrics

### 2. Create Your First Dataset
- Click **Synthetic Studio** in left sidebar
- Fill in parameters:
  - Name: "My First Dataset"
  - Image Count: 50
  - Components: 5
  - Difficulty: Medium
  - Seed: 42
- Click **Generate Dataset**
- Wait 5-15 minutes for generation

### 3. Run an Evaluation
- Once dataset is ready (status = "Ready")
- Click **Model Arena** in sidebar
- Select the dataset you created
- Choose model: "Demo" (free, offline)
- Click **Run Evaluation**
- Results appear in 2-5 minutes

### 4. View Results
- Click on completed evaluation
- See metrics: Accuracy, Precision, Recall, F1
- View per-category and per-difficulty performance
- Check cost and latency analysis

### 5. Generate a Report
- Click **Certified Reports** in sidebar
- Select completed evaluation
- Download PDF, JSON, or CSV report

---

## 🔑 API Keys (Optional)

For real model testing (not needed for Demo mode):

### OpenAI GPT-4o
1. Get key from https://platform.openai.com/api-keys
2. Click Settings → API Keys
3. Copy key

### Google Gemini
1. Get key from https://aistudio.google.com/app/apikey
2. Create new API key
3. Copy key

### Anthropic Claude
1. Get key from https://console.anthropic.com/
2. Create new API key
3. Copy key

### Add Keys to VisionForge
- Settings → scroll to "API Keys"
- Paste your keys
- Click "Save Settings"
- Or set environment variables:
  ```bash
  export OPENAI_API_KEY="sk-..."
  export GEMINI_API_KEY="AIza..."
  export ANTHROPIC_API_KEY="sk-ant-..."
  ```

---

## 📊 Understanding the Dashboard

### Overview Tab
- **KPIs**: Total images, questions, evaluated models, accuracy
- **Category Distribution**: Visual tasks by reasoning type
- **Model Accuracy**: Performance across capabilities
- **Datasets**: Browse all created benchmarks

### Synthetic Studio Tab
- Generate new datasets
- Parametric 3D scene generation
- Automated question creation
- 8-stage validation

### Model Arena Tab
- Run evaluations on your datasets
- Test different models (demo or real API)
- Track evaluation progress
- View detailed results and metrics

### Analytics Tab
- Overall benchmark statistics
- Trending models and performance
- Category-wise accuracy
- Historical data

### Certified Reports Tab
- Download professional PDF reports
- Export raw data as JSON
- Get tabular CSV export
- Share markdown summaries

### Settings Tab
- Configure API keys
- Enable/disable demo mode
- Adjust batch size and timeouts
- System preferences

---

## 🆘 Troubleshooting

### "Cannot connect to localhost:8000"
- Check if services are running: `docker-compose ps`
- Restart: `docker-compose restart`
- View logs: `docker-compose logs app`

### "Database connection error"
- Wait 30 seconds for database to initialize
- Check database status: `docker-compose logs postgres`
- Verify DATABASE_URL is correct in .env

### "Frontend not loading"
- Check if frontend build exists: `ls frontend/dist/`
- Rebuild frontend: `cd frontend && npm run build && cd ..`
- Clear browser cache (Ctrl+Shift+R or Cmd+Shift+R)

### "Evaluation stuck on 0%"
- Wait 2-3 minutes for first batch
- Check logs: `docker-compose logs app`
- Try with smaller dataset (max_questions=10)

### "API key not working"
- Verify key is correct in Settings
- Check key has proper permissions
- Try Demo mode first (no API key needed)
- Check rate limits (may have hit limit)

---

## 🚀 Common Tasks

### Generate Multiple Datasets
```
1. Synthetic Studio → Fill form
2. Click "Generate Dataset"
3. Repeat for different parameters
4. Datasets appear in Overview
```

### Compare Model Performance
```
1. Create dataset
2. Model Arena → Run evaluation for Model A
3. Model Arena → Run evaluation for Model B on same dataset
4. Analytics → Compare accuracy, cost, latency
```

### Export Results
```
1. Complete evaluation
2. Certified Reports
3. Choose format (PDF/JSON/CSV)
4. Download file
```

### Find Model Blind Spots
```
1. Model Arena → Run evaluation
2. Visual Blind Spot Discovery
3. Select base scene and perturbation type
4. Test where model fails on small changes
```

---

## 📚 Documentation

- **Full User Guide**: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- **API Documentation**: [docs/API.md](docs/API.md)
- **Deployment Guide**: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **Interactive API Docs**: http://localhost:8000/docs
- **OpenAPI/Swagger UI**: http://localhost:8000/redoc

---

## 💡 Tips & Tricks

### For Testing
- Use **Demo Mode** (offline simulator)
- Smaller datasets (20-30 images) are faster
- Try Easy difficulty first to understand system

### For Production
- Set up PostgreSQL for scalability
- Configure GEMINI/OPENAI/ANTHROPIC keys
- Use provided Dockerfile for deployment
- Set DEBUG=False in .env
- Configure SSL certificates

### For Development
- Local Python setup is fastest for coding
- Use `pytest tests/` to run test suite
- Frontend dev server: `cd frontend && npm run dev`
- Backend hot reload: `uvicorn backend.app.main:app --reload`

---

## 🎯 Next Steps

### Learn More
- Read [docs/USER_GUIDE.md](docs/USER_GUIDE.md) for detailed features
- Check [docs/API.md](docs/API.md) for API integration
- Review [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production setup

### Join Community
- Star on GitHub ⭐
- Report issues and feature requests
- Share your benchmarking results

### Get Support
- Email: support@visionforge.ai
- GitHub Issues: Report bugs
- Documentation: Available in /docs

---

## ✅ Verification Checklist

After starting VisionForge AI:

- [ ] Dashboard loads at http://localhost:8000
- [ ] API docs accessible at http://localhost:8000/docs
- [ ] Can create new dataset in Synthetic Studio
- [ ] Can run evaluation in Model Arena
- [ ] Can view results and metrics
- [ ] Can generate and download report
- [ ] Settings page loads and responds

**All checked?** You're ready to start benchmarking! 🎉

---

**Questions?** Check the full documentation or reach out for support.

Happy benchmarking! 🚀
