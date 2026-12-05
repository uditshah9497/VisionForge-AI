# VisionForge AI - User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Creating Synthetic Datasets](#creating-synthetic-datasets)
3. [Running Evaluations](#running-evaluations)
4. [Analyzing Results](#analyzing-results)
5. [Discovering Blind Spots](#discovering-blind-spots)
6. [Generating Reports](#generating-reports)
7. [FAQ](#faq)

---

## Getting Started

### First Time Setup

1. **Access the Dashboard**
   - Navigate to `http://localhost:8000` in your browser
   - You'll see the Overview dashboard with key metrics

2. **Configure API Keys** (Optional)
   - Click **Settings** in the left sidebar
   - Enter your API keys for:
     - Google Gemini (for Gemini 1.5/2.0)
     - OpenAI (for GPT-4o)
     - Anthropic (for Claude 3.5 Sonnet)
   - Leave empty to use **Demo Mode** (offline testing)

3. **Enable Demo Mode**
   - Demo Mode allows testing without API keys
   - Uses calibrated offline simulator
   - Perfect for local development

### Understanding the Dashboard

**Overview Tab:**
- Key Performance Indicators (KPIs) showing total images, questions, validated tasks
- Distribution of tasks by reasoning category
- Average model accuracy across evaluations
- List of your synthetic benchmarks

---

## Creating Synthetic Datasets

### What is a Synthetic Dataset?

A synthetic dataset contains:
- **Parametric scenes**: Procedurally generated 3D assembly images
- **Visual questions**: Automatically generated reasoning questions
- **Ground truth answers**: Deterministic, verifiable without LLMs
- **8-stage validation**: Quality-gated through automated checks

### Creating a New Dataset

1. **Navigate to Synthetic Studio**
   - Click **Synthetic Studio** in the left sidebar

2. **Fill in Dataset Parameters**
   - **Name**: Unique identifier (e.g., "Assembly-Q4-2024")
   - **Description**: Optional description
   - **Domain**: Select Assembly, Manufacturing, or Inspection
   - **Image Family**: Standard, Premium, or Minimal
   - **Difficulty**: Easy, Medium, or Hard
   - **Image Count**: 10-500 images (affects generation time)
   - **Components per Scene**: 2-15 components per image
   - **Seed**: Random seed for reproducibility (use same seed to regenerate identical dataset)

3. **Click "Generate Dataset"**
   - Generation typically takes 5-30 minutes depending on image count
   - You can monitor progress in the Recent Datasets panel
   - Dataset will appear in the Overview once complete

### Dataset Status

- **Created**: Just created, not yet generated
- **Generating**: Currently processing images and questions
- **Ready**: Complete and ready for evaluation
- **Error**: Generation failed (check logs)

### Understanding Validation

All generated datasets go through 8-stage validation:

1. **Image Quality**: Render integrity check
2. **Question Grammar**: Syntax and semantic validation
3. **Ground Truth Feasibility**: Answer verifiable without LLM
4. **No Answer Leakage**: Strict checking for ground truth exposure
5. **Difficulty Consistency**: Proper difficulty classification
6. **Category Accuracy**: Correct reasoning category
7. **Task Uniqueness**: No duplicate patterns
8. **Final Certification**: Approved for benchmarking

**Pass Rate**: Shows what % of generated tasks passed all 8 stages

---

## Running Evaluations

### What is an Evaluation?

An evaluation runs your dataset through a multimodal model to:
- Measure accuracy on visual reasoning tasks
- Calculate precision, recall, and F1 scores
- Track response latencies
- Estimate costs
- Identify failure modes

### Starting an Evaluation

1. **Navigate to Model Arena**
   - Click **Model Arena** in the left sidebar

2. **Select Parameters**
   - **Dataset**: Pick a "Ready" status dataset
   - **Model**: Choose from available models
   - **Provider**: Select API provider (or Demo for offline)
   - **Max Questions**: How many questions to evaluate (or 0 for all)

3. **Click "Run Evaluation"**
   - System will start processing
   - View progress in the "Active Runs" section
   - Evaluation typically takes 5-60 minutes depending on dataset size

### Demo vs. Real Mode

**Demo Mode:**
- Uses offline simulator (no API calls)
- Fast and free
- Results clearly marked as "DEMO"
- Perfect for testing and development

**Real Mode:**
- Uses actual model APIs (Gemini, OpenAI, Anthropic)
- Consumes API credits
- Realistic performance metrics
- Results marked as "LIVE"

### Available Models

#### OpenAI
- **GPT-4o**: Multimodal, vision-capable, state-of-the-art accuracy
- Pricing: $5.00 per 1M input tokens, $15.00 per 1M output tokens

#### Google Gemini
- **Gemini 2.0**: Multimodal, very long context (1M tokens)
- **Gemini 1.5 Pro**: Multimodal, good accuracy and speed
- Pricing: $3.50 per 1M input, $10.50 per 1M output

#### Anthropic
- **Claude 3.5 Sonnet**: Multimodal, strong reasoning
- Pricing: $3.00 per 1M input, $15.00 per 1M output

---

## Analyzing Results

### Evaluation Overview

After an evaluation completes, view results:

1. **Click on completed run** in Model Arena
2. **View Key Metrics**:
   - **Accuracy**: % of questions answered correctly
   - **Precision**: % of predicted positives that are correct
   - **Recall**: % of actual positives that were found
   - **F1 Score**: Harmonic mean of precision and recall
   - **Cost Effectiveness**: Cost per evaluation and accuracy per dollar

### Understanding Metrics

**Accuracy**
```
Correct Answers / Total Answers
Example: 92/100 = 92% accuracy
```

**Precision** (for classification tasks)
```
True Positives / (True Positives + False Positives)
"Of what the model said was defective, how many actually were?"
```

**Recall** (for classification tasks)
```
True Positives / (True Positives + False Negatives)
"Of all the actual defects, how many did the model find?"
```

**F1 Score**
```
2 * (Precision * Recall) / (Precision + Recall)
Balanced metric when precision/recall trade-off matters
```

**Confidence Intervals**
```
95% confidence that true accuracy is within this range
Wider intervals = less certain (smaller dataset)
```

### Per-Category Performance

View how the model performs on specific reasoning types:
- **Spatial Reasoning**: Understanding spatial relationships
- **Object Counting**: Accurate counting of items
- **Part Identification**: Identifying specific components
- **Defect Detection**: Finding manufacturing defects
- **Text Parsing**: Reading and interpreting text

### Per-Difficulty Performance

Compare how difficulty levels affect accuracy:
- **Easy**: Straightforward visual questions
- **Medium**: Requires some reasoning
- **Hard**: Complex spatial or logical reasoning

### Latency Analysis

Monitor model response times:
- **p50**: Median response time (50th percentile)
- **p95**: 95th percentile (slow outliers)
- **p99**: 99th percentile (very slow outliers)
- **Mean**: Average response time
- **Min/Max**: Range of response times

### Cost Effectiveness

Track spending and efficiency:
- **Cost per Evaluation**: Total run cost / number of questions
- **Cost per Correct**: Total cost / number of correct answers
- **Accuracy per Dollar**: Accuracy / total cost
- **Total Cost**: Full cost for the evaluation run

---

## Discovering Blind Spots

### What are Blind Spots?

Blind spots are pairs of related questions where:
- Model correctly answers the base question
- Model fails on a small perturbation of the base question
- Reveals weaknesses in model understanding

### Example Blind Spot

**Base Image**: Assembly with all correct components
- Question: "Are all components properly aligned?"
- Model Answer: "Yes" ✅ Correct

**Perturbed Image**: Same assembly with slight lighting change
- Same Question: "Are all components properly aligned?"
- Model Answer: "No" ❌ Incorrect

**Insight**: Model is sensitive to lighting conditions and may confuse lighting artifacts with actual defects.

### Generating Blind Spots

1. **Navigate to Visual Blind Spot Discovery**
   - Click **Visual Blind Spot Discovery** in sidebar

2. **Select Parameters**
   - **Base Scene**: Original scene to start with
   - **Perturbation Type**: Choose modification:
     - Lighting variation
     - Component addition/removal
     - Perspective change
     - Color shift
     - Noise addition
   - **Model**: Which model to test

3. **Analyze Results**
   - View base and perturbed images side-by-side
   - See where model fails
   - Understand the weakness
   - Identify which perturbation types are problematic

### Blind Spot Statistics

After running multiple blind spot discoveries:
- **Most Common Failure Mode**: Which perturbation type breaks most models?
- **Model Sensitivity**: Which models are most affected?
- **Significance Score**: How critical is this weakness? (0-1 scale)

### Using Blind Spots

Blind spots help:
1. **Identify model weaknesses** before production deployment
2. **Compare models** on robustness, not just accuracy
3. **Improve training data** by focusing on failure modes
4. **Understand limitations** of vision models

---

## Generating Reports

### Report Types

VisionForge generates professional reports in multiple formats:

**PDF Report** (Recommended)
- Executive summary
- Methodology and setup
- Key metrics and visualizations
- Per-category analysis
- Difficulty-tier breakdown
- Failure mode analysis
- Recommendations
- Publication-ready format

**JSON Report**
- Complete raw data
- Programmatic access
- Integration with other tools
- Full metric details

**CSV Report**
- Tabular format
- Individual task responses
- Easy import to Excel/analytics
- Per-question breakdown

**Markdown Report**
- Text format
- GitHub-compatible
- Version control friendly

### Generating a Report

1. **Complete an Evaluation**
   - Run must have status "completed"

2. **Navigate to Certified Reports**
   - Click **Certified Reports** in sidebar

3. **Select Format**
   - Choose PDF, JSON, CSV, or Markdown

4. **Download Report**
   - Click download button
   - Reports automatically include:
     - Evaluation date and time
     - Model and provider info
     - Full metric breakdown
     - Demo vs. Live designation

### Report Contents

**Executive Summary**
- 1-page overview of results
- Key metrics at a glance
- Quick pass/fail assessment

**Methodology**
- Dataset description
- Model configuration
- Evaluation parameters
- Validation checks performed

**Results**
- Detailed metric tables
- Charts and visualizations
- Per-category breakdown
- Per-difficulty breakdown

**Analysis**
- Failure mode categorization
- Strength and weakness summary
- Recommendations for improvement
- Limitations and caveats

**Data**
- Full raw results table
- Individual task details
- Latency and cost breakdown

---

## FAQ

### Q: What's the difference between Demo and Real mode?

**Demo Mode:**
- Offline simulation (no API calls)
- Fast (seconds to complete)
- Free
- Results marked "DEMO"
- Perfect for testing

**Real Mode:**
- Actual model APIs
- Slower (minutes to complete)
- Costs API credits
- Results marked "LIVE"
- Realistic metrics

### Q: How long does dataset generation take?

Typically 5-30 minutes depending on:
- Number of images (more = longer)
- Complexity level (hard > medium > easy)
- System resources available

### Q: Can I reuse the same seed to regenerate identical datasets?

Yes! Using the same seed produces identical:
- Scene parameters
- Component positions
- Lighting setup
- Generated questions

This enables reproducible benchmarks.

### Q: What if evaluation gets interrupted?

The system tracks progress per question. If interrupted:
1. The run will show partial results
2. You can view metrics on completed questions
3. Retry the full evaluation later

### Q: Which model should I use?

- **GPT-4o**: Best overall accuracy (~92-95%), higher cost
- **Gemini 2.0**: Very good accuracy (~90-93%), better for long context
- **Claude 3.5 Sonnet**: Good accuracy (~88-91%), good for reasoning
- **Demo**: Perfect for testing without costs

For first time, try Demo mode to understand the system!

### Q: How much do evaluations cost?

Roughly:
- **GPT-4o**: $0.05-0.10 per question
- **Gemini**: $0.02-0.05 per question
- **Claude**: $0.03-0.07 per question
- **Demo**: Free

Exact cost depends on model and question complexity.

### Q: Can I filter questions by difficulty?

Yes! In the **Validation Center** and results:
- View separate accuracy for easy/medium/hard
- Run evaluations on subsets
- Understand model performance curve

### Q: How do I export my datasets?

Currently, datasets are stored in the database. Future versions will support:
- ZIP export with all images and metadata
- Format conversion (COCO, Pascal VOC)
- Dataset versioning

### Q: Can I delete datasets or evaluations?

Currently data is immutable (no deletion) for:
- Audit trail integrity
- Reproducibility
- Compliance

Contact admin if deletion is needed.

### Q: Is my data secure?

**Security features:**
- No ground truth leakage to models
- API keys stored securely (never in logs)
- Results encrypted at rest (with database encryption)
- Audit logging of all operations
- Database backups encrypted

**Demo Mode:** No external API calls, all offline

### Q: Can I integrate this with my CI/CD pipeline?

Yes! VisionForge exposes a full REST API:
- Generate datasets programmatically
- Start evaluations from your pipeline
- Pull results and reports
- See [API Documentation](./API.md)

### Q: What if I hit API rate limits?

For model APIs:
- OpenAI: 1,500 requests/minute for GPT-4o
- Gemini: 100 requests/minute (adjust in settings)
- Anthropic: Depends on account tier

VisionForge respects rate limits and queues requests.

### Q: Can I compare multiple models head-to-head?

Yes! Run separate evaluations for each model on the same dataset, then:
1. View each evaluation result separately
2. Click "Compare Models" (future feature)
3. Analytics View shows all models together

### Q: What's the minimum/maximum dataset size?

- **Minimum**: 10 images, generates ~40 questions
- **Maximum**: 500 images, generates ~2000 questions
- For larger datasets, run multiple generations

---

## Support

- **Email**: support@visionforge.ai
- **Issues**: GitHub Issues
- **Documentation**: `/docs/`
- **API Docs**: `http://localhost:8000/docs`

Enjoying VisionForge? Star us on GitHub! ⭐
