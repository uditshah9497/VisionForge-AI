# VisionForge AI - API Documentation

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently, VisionForge AI uses no authentication. For production, implement JWT token-based auth.

## Response Format
All responses are JSON with standard structure:

### Success Response
```json
{
  "data": { /* ... */ },
  "status": "success",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Error Response
```json
{
  "error": "Error message",
  "status": "error",
  "timestamp": "2024-01-01T12:00:00Z",
  "request_id": "req-123456"
}
```

---

## API Endpoints

### Health & Status

#### GET /health
Check API health status.

**Response:**
```json
{
  "status": "ok",
  "version": "1.0.0",
  "database": "connected",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

#### GET /models
List available models.

**Response:**
```json
[
  {
    "name": "GPT-4o",
    "provider": "openai",
    "vision_capable": true,
    "max_input_tokens": 128000
  },
  {
    "name": "Gemini 2.0",
    "provider": "gemini",
    "vision_capable": true,
    "max_input_tokens": 1000000
  }
]
```

---

### Datasets

#### POST /datasets/generate
Generate a new synthetic dataset.

**Request:**
```json
{
  "name": "Assembly-Q4",
  "description": "Q4 industrial assembly benchmark",
  "domain": "Assembly",
  "image_family": "Standard",
  "image_count": 100,
  "components_per_scene": 5,
  "difficulty": "medium",
  "defect_types": ["missing_component", "misalignment"],
  "lighting": "neutral",
  "seed": 42
}
```

**Response:**
```json
{
  "id": "ds_abc123",
  "name": "Assembly-Q4",
  "num_scenes": 100,
  "num_questions": 400,
  "status": "generating",
  "created_at": "2024-01-01T12:00:00Z"
}
```

**Status Codes:**
- `202 Accepted`: Generation started
- `400 Bad Request`: Invalid parameters
- `409 Conflict`: Dataset name already exists

#### GET /datasets
List all datasets.

**Query Parameters:**
- `limit`: Number of datasets (default: 50)
- `offset`: Pagination offset (default: 0)
- `status`: Filter by status (created, generating, ready, error)

**Response:**
```json
[
  {
    "id": "ds_abc123",
    "name": "Assembly-Q4",
    "domain": "Assembly",
    "num_scenes": 100,
    "num_questions": 400,
    "difficulty": "medium",
    "status": "ready",
    "seed": 42,
    "created_at": "2024-01-01T12:00:00Z"
  }
]
```

#### GET /datasets/{dataset_id}
Get detailed dataset information.

**Response:**
```json
{
  "id": "ds_abc123",
  "name": "Assembly-Q4",
  "description": "Q4 industrial assembly benchmark",
  "domain": "Assembly",
  "image_family": "Standard",
  "num_scenes": 100,
  "num_questions": 400,
  "validated_questions": 395,
  "rejected_questions": 5,
  "difficulty": "medium",
  "status": "ready",
  "seed": 42,
  "created_at": "2024-01-01T12:00:00Z",
  "statistics": {
    "category_distribution": {
      "spatial_reasoning": 100,
      "object_counting": 95,
      "part_identification": 90
    }
  }
}
```

---

### Questions

#### GET /questions
List questions with optional filtering.

**Query Parameters:**
- `category`: Filter by reasoning category
- `difficulty`: Filter by difficulty level (easy, medium, hard)
- `status`: Filter by status (validated, rejected, pending)
- `dataset_id`: Filter by dataset
- `limit`: Number of questions (default: 50)
- `offset`: Pagination offset (default: 0)

**Response:**
```json
[
  {
    "id": "q_xyz789",
    "dataset_id": "ds_abc123",
    "question_text": "How many components are missing?",
    "category": "object_counting",
    "difficulty": "medium",
    "expected_answer": "2",
    "answer_type": "number",
    "image_path": "/data/artifacts/scene_001.png",
    "status": "validated",
    "created_at": "2024-01-01T12:00:00Z"
  }
]
```

#### GET /questions/{question_id}
Get detailed question information.

**Response:** Same as individual question object from list.

---

### Validation

#### GET /validation/summary
Get validation statistics.

**Response:**
```json
{
  "total_questions": 400,
  "passed_questions": 395,
  "failed_questions": 5,
  "pass_rate": 98.75,
  "validation_pipeline": {
    "image_quality": 400,
    "grammar_check": 395,
    "ground_truth_feasibility": 395,
    "no_answer_leakage": 395,
    "difficulty_consistency": 395,
    "category_accuracy": 395,
    "uniqueness_check": 395,
    "final_certification": 395
  }
}
```

---

### Evaluations

#### POST /evaluations/run
Start a new evaluation run.

**Request:**
```json
{
  "dataset_id": "ds_abc123",
  "model_name": "GPT-4o",
  "provider": "openai",
  "max_questions": 50
}
```

**Response:**
```json
{
  "id": "run_abc123",
  "dataset_id": "ds_abc123",
  "model_name": "GPT-4o",
  "provider": "openai",
  "status": "running",
  "total_questions": 50,
  "completed_questions": 0,
  "is_demo": false,
  "created_at": "2024-01-01T12:00:00Z"
}
```

**Status Codes:**
- `202 Accepted`: Evaluation started
- `400 Bad Request`: Invalid parameters
- `401 Unauthorized`: Missing API key for specified provider

#### GET /evaluations
List all evaluation runs.

**Query Parameters:**
- `status`: Filter by status (running, completed, failed)
- `provider`: Filter by provider
- `dataset_id`: Filter by dataset

**Response:**
```json
[
  {
    "id": "run_abc123",
    "dataset_id": "ds_abc123",
    "model_name": "GPT-4o",
    "provider": "openai",
    "status": "completed",
    "total_questions": 50,
    "completed_questions": 50,
    "accuracy": 92.5,
    "precision": 0.95,
    "recall": 0.90,
    "f1_score": 0.925,
    "total_cost": 2.50,
    "total_tokens": 25000,
    "is_demo": false,
    "created_at": "2024-01-01T12:00:00Z",
    "completed_at": "2024-01-01T12:30:00Z"
  }
]
```

#### GET /evaluations/{run_id}
Get detailed evaluation results.

**Response:**
```json
{
  "id": "run_abc123",
  "dataset_id": "ds_abc123",
  "model_name": "GPT-4o",
  "provider": "openai",
  "status": "completed",
  "total_questions": 50,
  "completed_questions": 50,
  "metrics": {
    "accuracy": 92.5,
    "precision": 0.95,
    "recall": 0.90,
    "f1_score": 0.925,
    "mae": 0.15,
    "confidence_interval_95": [0.90, 0.95],
    "latency_percentiles": {
      "p50": 150,
      "p95": 450,
      "p99": 500,
      "mean": 180,
      "min": 100,
      "max": 520
    }
  },
  "per_category_metrics": {
    "spatial_reasoning": {
      "accuracy": 95.0,
      "count": 10
    },
    "object_counting": {
      "accuracy": 90.0,
      "count": 20
    }
  },
  "per_difficulty_metrics": {
    "easy": {
      "accuracy": 98.0,
      "count": 15
    },
    "medium": {
      "accuracy": 92.0,
      "count": 25
    },
    "hard": {
      "accuracy": 85.0,
      "count": 10
    }
  },
  "cost_effectiveness": {
    "cost_per_evaluation": 0.05,
    "cost_per_correct": 0.054,
    "accuracy_per_dollar": 18.5
  },
  "failure_analysis": {
    "total_failures": 4,
    "failure_modes": {
      "object_counting_error": 2,
      "spatial_misunderstanding": 1,
      "text_parsing_error": 1
    }
  },
  "results": [
    {
      "question_id": "q_xyz789",
      "model_response": "2",
      "expected_answer": "2",
      "is_correct": true,
      "response_time_ms": 150,
      "tokens_used": 450
    }
  ],
  "is_demo": false,
  "created_at": "2024-01-01T12:00:00Z",
  "completed_at": "2024-01-01T12:30:00Z"
}
```

---

### Blind Spot Discovery

#### POST /blind-spot/generate
Generate a blind spot pair for a model.

**Request:**
```json
{
  "base_seed": 42,
  "perturbation_type": "lighting_variation",
  "provider": "openai",
  "model_name": "GPT-4o"
}
```

**Response:**
```json
{
  "id": "bs_abc123",
  "base_question_id": "q_xyz789",
  "perturbed_question_id": "q_xyz790",
  "perturbation_type": "lighting_variation",
  "model_name": "GPT-4o",
  "base_correct": true,
  "perturbed_correct": false,
  "failure_significance": 0.85,
  "created_at": "2024-01-01T12:00:00Z"
}
```

#### GET /blind-spot/pairs
List blind spot pairs.

**Query Parameters:**
- `model_name`: Filter by model name
- `perturbation_type`: Filter by perturbation type

**Response:** Array of blind spot pair objects.

---

### Analytics

#### GET /analytics/overview
Get overall benchmark analytics.

**Response:**
```json
{
  "total_images_generated": 5000,
  "total_questions_generated": 20000,
  "validated_tasks": 19500,
  "rejected_tasks": 500,
  "validation_pass_rate": 97.5,
  "evaluation_runs_count": 25,
  "average_model_accuracy": 87.3,
  "category_distribution": {
    "spatial_reasoning": 5000,
    "object_counting": 5000,
    "part_identification": 5000,
    "defect_detection": 5000
  },
  "accuracy_by_category": {
    "spatial_reasoning": 92.0,
    "object_counting": 85.5,
    "part_identification": 88.3,
    "defect_detection": 83.2
  },
  "top_performing_models": [
    {
      "name": "GPT-4o",
      "provider": "openai",
      "accuracy": 92.5,
      "runs": 5
    }
  ]
}
```

---

### Reports

#### GET /reports
List all generated reports.

**Response:**
```json
[
  {
    "id": "rep_abc123",
    "run_id": "run_abc123",
    "report_format": "pdf",
    "file_path": "/data/reports/run_abc123.pdf",
    "created_at": "2024-01-01T12:00:00Z"
  }
]
```

#### GET /reports/{filename}/download
Download a report file.

**Response:** File download (pdf/json/csv/md)

---

## Error Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created |
| 202 | Accepted - Request accepted for processing |
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - API key missing or invalid |
| 404 | Not Found - Resource doesn't exist |
| 409 | Conflict - Resource already exists |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error - Server error |
| 503 | Service Unavailable - Service temporarily down |

---

## Rate Limiting

API endpoints are rate limited:
- **Standard**: 100 requests/minute
- **Evaluation Runs**: 10 runs/minute
- **Report Generation**: 5 reports/minute

Include `X-Rate-Limit-*` headers in responses.

---

## Pagination

For list endpoints:
```
GET /datasets?limit=20&offset=0
```

Response includes:
```json
{
  "data": [ /* ... */ ],
  "pagination": {
    "total": 100,
    "limit": 20,
    "offset": 0,
    "has_more": true
  }
}
```

---

## Webhooks (Future)

Future versions will support webhooks for:
- Dataset generation completion
- Evaluation run completion
- Report generation

---

## Code Examples

### Python
```python
import requests

BASE_URL = "http://localhost:8000/api"

# List datasets
response = requests.get(f"{BASE_URL}/datasets")
datasets = response.json()

# Start evaluation
eval_request = {
    "dataset_id": datasets[0]["id"],
    "model_name": "GPT-4o",
    "provider": "openai"
}
response = requests.post(f"{BASE_URL}/evaluations/run", json=eval_request)
run = response.json()

# Get results
response = requests.get(f"{BASE_URL}/evaluations/{run['id']}")
results = response.json()
```

### JavaScript/TypeScript
```typescript
const BASE_URL = "http://localhost:8000/api";

// List datasets
const datasets = await fetch(`${BASE_URL}/datasets`).then(r => r.json());

// Start evaluation
const run = await fetch(`${BASE_URL}/evaluations/run`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    dataset_id: datasets[0].id,
    model_name: 'GPT-4o',
    provider: 'openai'
  })
}).then(r => r.json());

// Get results
const results = await fetch(`${BASE_URL}/evaluations/${run.id}`).then(r => r.json());
```

---

## See Also

- [Interactive API Docs](http://localhost:8000/docs)
- [ReDoc Documentation](http://localhost:8000/redoc)
- [Deployment Guide](./DEPLOYMENT.md)
- [User Guide](./USER_GUIDE.md)
