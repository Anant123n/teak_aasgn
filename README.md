# Candidate Management API

A simple backend API to manage candidates for a recruitment system, built with **FastAPI** and **Python**.

## Features

- **Create Candidate** — `POST /candidates`
- **List Candidates** — `GET /candidates` (with optional `?status=` filter)
- **Get Candidate** — `GET /candidates/{id}`
- **Update Status** — `PUT /candidates/{id}/status`

### Status Values

Candidates move through the pipeline: `applied` → `interview` → `selected` / `rejected`

## Quick Start

### 1. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at **http://127.0.0.1:8000**

### 4. Interactive Docs

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## API Usage Examples

### Create a Candidate

```bash
curl -X POST http://127.0.0.1:8000/candidates \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com", "skill": "Python", "status": "applied"}'
```

### Get All Candidates

```bash
curl http://127.0.0.1:8000/candidates
```

### Filter by Status

```bash
curl http://127.0.0.1:8000/candidates?status=interview
```

### Update Candidate Status

```bash
curl -X PUT http://127.0.0.1:8000/candidates/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "interview"}'
```

## Running Tests

```bash
pip install pytest httpx
pytest tests/ -v
```

## Project Structure

```
├── app/
│   ├── __init__.py       # Package init
│   ├── main.py           # FastAPI app & route handlers
│   ├── models.py         # Pydantic schemas & validation
│   └── database.py       # In-memory data store
├── tests/
│   └── test_api.py       # Integration tests
├── requirements.txt      # Python dependencies
└── README.md
```
