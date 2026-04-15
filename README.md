# Gender Classifier API

A FastAPI-based REST API that classifies names by gender using the [Genderize.io API](https://genderize.io/). This project integrates with an external API, processes the response, and returns structured gender classification data with confidence metrics.

## Project Overview

This is a Stage 0 task from the HNG 14 Backend Wizards challenge. The API provides a single endpoint that:

- Takes a name as a query parameter
- Calls the Genderize API to predict gender
- Processes and enriches the response with computed fields
- Returns structured JSON with confidence scores and metadata

### Key Features

- **Gender Classification**: Determines if a name is likely male or female
- **Confidence Scoring**: Computed based on probability and sample size thresholds
- **UTC Timestamps**: All responses include `processed_at` in ISO 8601 UTC format
- **Robust Error Handling**: Comprehensive validation and edge case handling
- **Production-Ready**: HTTP connection pooling, CORS support, and async processing
- **Fast Response Times**: Sub-500ms response times (excluding external API latency)

## API Endpoint

### Classify Name

```
GET /api/classify?name={name}
```

#### Success Response (200 OK)

```json
{
  "status": "success",
  "data": {
    "name": "john",
    "gender": "male",
    "probability": 0.99,
    "sample_size": 1234,
    "is_confident": true,
    "processed_at": "2026-04-15T12:00:00Z"
  }
}
```

#### Error Responses

**400 Bad Request** - Missing or empty name parameter:
```json
{
  "status": "error",
  "message": "Name parameter is required and cannot be empty"
}
```

**422 Unprocessable Entity** - Invalid name type:
```json
{
  "status": "error",
  "message": "Name must be a string"
}
```

**404 Not Found** - No prediction available:
```json
{
  "status": "error",
  "message": "No prediction available for the provided name"
}
```

**500/502 Server Error** - Upstream or server failure:
```json
{
  "status": "error",
  "message": "Failed to process request"
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Either "success" or "error" |
| `data` / `message` | object/string | Response data on success, error message on failure |
| `name` | string | The name that was classified (lowercase) |
| `gender` | string | Predicted gender: "male" or "female" |
| `probability` | float | Confidence between 0 and 1 |
| `sample_size` | integer | Number of samples from Genderize API |
| `is_confident` | boolean | True when probability ≥ 0.7 AND sample_size ≥ 100 |
| `processed_at` | string | ISO 8601 UTC timestamp |

## Getting Started

### Prerequisites

- Python 3.12 or higher
- pip or uv package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd gender-classifier-api
   ```

2. **Create a virtual environment** (optional but recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   
   Using pip:
   ```bash
   pip install -r requirements.txt
   ```
   
   Or using uv (faster):
   ```bash
   uv sync
   ```

### Running Locally

1. **Start the development server**
   ```bash
   uvicorn app.main:app --reload
   ```
   
   The server will start at `http://localhost:8000`

2. **Test the endpoint**
   
   Open your browser or use curl:
   ```bash
   curl "http://localhost:8000/api/classify?name=john"
   ```
   
   Or with Python:
   ```python
   import requests
   response = requests.get("http://localhost:8000/api/classify?name=john")
   print(response.json())
   ```

3. **View API documentation**
   
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Running in Production

The API is configured to run on Heroku, Railway, Vercel, or any cloud platform that supports Python.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Project Structure

```
gender-classifier-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app setup, CORS, lifespan
│   ├── dependancies.py         # Dependency injection (HTTP client)
│   └── routers/
│       ├── __init__.py
│       └── classify.py         # Classification endpoint handler
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Project configuration
├── Procfile                   # Heroku deployment config
├── README.md                  # This file
└── lessons.txt                # Key learnings
```

## Key Implementation Details

### Confidence Logic

A prediction is considered "confident" when **both** of these conditions are met:
- `probability >= 0.7` (70% or higher)
- `sample_size >= 100` (at least 100 samples)

If either condition fails, `is_confident` is `false`.

### Timestamp Generation

The `processed_at` timestamp is generated on every request using UTC timezone in ISO 8601 format:
```python
from datetime import datetime, timezone
processed_at = datetime.now(timezone.utc).isoformat()
```

### HTTP Connection Pooling

The API uses FastAPI's lifespan context manager to create a single `httpx.AsyncClient` at startup, which is reused across all requests for efficiency:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient()
    yield
    await app.state.client.aclose()
```

### CORS Support

The API allows requests from any origin to support integration with frontend applications:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)
```

## Technologies Used

- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running the application
- **httpx**: Async HTTP client for calling external APIs
- **Pydantic**: Data validation using Python type annotations

## Key Learnings

During the development of this project, several important software engineering principles were applied:

### Software Engineering Principles

1. **Separation of Concerns**: The architecture separates HTTP handling (route layer), business logic (processing functions), and dependency injection (dependencies file). Each component has a single responsibility.

2. **Design Before Code**: The entire request flow was mapped out in plain English before implementation, preventing architectural mistakes and rework.

3. **Understanding Data Contracts**: Before implementing transformation logic, we clearly defined what data enters the system, what we return, and what happens in between.

### Production Patterns

1. **HTTP Connection Pooling with Lifespan**: Instead of creating a new HTTP client on every request (expensive), we use FastAPI's lifespan context manager to create one `httpx.AsyncClient` at startup and reuse it across all requests.

2. **Dependency Injection**: FastAPI's `Depends` pattern allows clean passing of shared resources like the HTTP client into route handlers without using global variables.

3. **Always Use UTC**: Backend systems explicitly generate timestamps in UTC. Using `datetime.now()` without timezone info is unpredictable across different deployment environments.

### API Design Best Practices

1. **Status Code and Body Agreement**: Response status codes and body content always align. Error messages carry error status codes, never returning 200 with an error body.

2. **HTTP Response Construction in Routes**: Business logic functions return plain data. Decisions about status codes and response formatting belong in the route handler, not deep in business logic.

3. **Validate Early, Validate Explicitly**: Input validation happens at the start of the request flow before any processing. We fail fast with clear error messages.

### Engineering Mindset

1. **Readable Over Clever**: Simple, clear solutions are preferred over complex ones. Readability and maintainability matter more than clever hacks.

2. **Decisive Ambiguity Resolution**: When requirements are unclear, we make reasonable decisions, implement them, and document the choice.

3. **No Debug Code in Production**: All `print` statements and debug code are removed before considering the project done. They pollute logs and can expose sensitive data.

4. **Comprehensive Testing**: Every case is tested, not just the happy path. Empty inputs, null responses, and upstream failures are all handled gracefully.

## Testing

Test the endpoint with various inputs:

```bash
# Success case
curl "http://localhost:8000/api/classify?name=john"

# Empty name (should fail)
curl "http://localhost:8000/api/classify?name="

# Missing name parameter (should fail)
curl "http://localhost:8000/api/classify"

# Name with special characters
curl "http://localhost:8000/api/classify?name=john-doe"

# Uncommon name (may return no prediction)
curl "http://localhost:8000/api/classify?name=xyzabc123"
```

## Error Handling

The API handles:
- ✅ Missing or empty name parameters
- ✅ Invalid name types
- ✅ Names with no predictions available
- ✅ External API failures
- ✅ Network timeouts
- ✅ Server errors

All errors return appropriate HTTP status codes with clear error messages.

## Deployment

The project includes a `Procfile` for easy deployment to Heroku-compatible platforms:

```bash
git push heroku main
```

Or deploy to Railway, Vercel, AWS, or other platforms following their respective documentation.

## Contributing

This is a learning project for the HNG 14 Backend Wizards challenge. Contributions are welcome.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please open an issue on the GitHub repository.

---

**Status**: ✅ Complete  
**Submission Deadline**: Thu, 16th Apr 2026 | 11:59pm GMT+1 (WAT)  
**Pass Mark**: 75/100
