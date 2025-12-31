# Lender Matching Platform

A loan underwriting and lender matching system that evaluates business loan applications against multiple lenders' credit policies. Built with FastAPI, React, and Hatchet workflows.

## Features

- **5 Pre-configured Lenders**: Stearns Bank, Apex Commercial, Advantage+, Citizens Bank, Falcon Equipment
- **Smart Matching Engine**: Evaluates applications against 18+ lender programs with detailed reasoning
- **Fit Score Ranking**: 0-100 scores based on margin above minimum requirements
- **Hatchet Workflows**: Parallel lender evaluation with built-in retry logic
- **Modern React UI**: Multi-step application form with real-time validation

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+, FastAPI, SQLAlchemy |
| Database | PostgreSQL 15 (or SQLite for dev) |
| Workflows | Hatchet SDK |
| Frontend | React 18, TypeScript, Vite |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (optional, for PostgreSQL)

### 1. Clone & Setup Backend

```bash
# Clone the repo
git clone https://github.com/yourusername/lender-matching-platform.git
cd lender-matching-platform

# Create virtual environment
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Seed the database (uses SQLite by default)
python seed_database.py

# Start the API server
uvicorn app.main:app --reload --port 8000
```

### 2. Setup Frontend

```bash
# In a new terminal
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### 3. Open the App

Navigate to http://localhost:5173

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client (React)                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Application │  │   Lender    │  │     Application         │  │
│  │    Form     │  │   Viewer    │  │    Detail + Results     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ /api/       │  │ /api/       │  │   Matching Engine       │  │
│  │ applications│  │ lenders     │  │   (13 Evaluators)       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │              Hatchet Workflow (Parallel Matching)           ││
│  │  ┌─────────┐  ┌───────────────┐  ┌─────────────┐           ││
│  │  │ Fetch   │  │ Evaluate Each │  │  Aggregate  │           ││
│  │  │ App +   │→ │ Lender (||)   │→ │  & Rank     │           ││
│  │  │ Lenders │  │ w/ Retries    │  │  Results    │           ││
│  │  └─────────┘  └───────────────┘  └─────────────┘           ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   PostgreSQL / SQLite                            │
│  ┌────────────┐  ┌────────────┐  ┌─────────────────────────────┐│
│  │  Lenders   │  │ Programs   │  │    Applications + Results   ││
│  │ + Criteria │  │ + Restrict │  │    + Guarantors             ││
│  └────────────┘  └────────────┘  └─────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

### Directory Structure

```
lender-matching-platform/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routes
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Matching engine
│   │   ├── workflows/        # Hatchet workflows
│   │   └── seed/             # Lender seed data
│   ├── tests/                # Unit tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # Reusable components
│   │   ├── pages/            # Route pages
│   │   ├── api/              # API client
│   │   └── types/            # TypeScript types
│   └── package.json
├── README.md
└── DECISIONS.md
```

---

## API Documentation

Once the backend is running, view interactive docs:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/applications` | Create loan application |
| `GET` | `/api/applications/{id}` | Get application details |
| `POST` | `/api/applications/{id}/match` | Run matching engine |
| `GET` | `/api/applications/{id}/results` | Get match results |
| `GET` | `/api/lenders` | List all lenders |
| `GET` | `/api/lenders/{id}` | Get lender with programs |

---

## Hatchet Workflow Integration

The matching engine uses Hatchet for parallel evaluation with automatic retries.

### Workflow Features

```python
@hatchet.workflow(name="lender-matching")
class LenderMatchingWorkflow:
    
    @hatchet.step(retries=3)  # Retry on failure
    async def fetch_application(self, context):
        ...
    
    @hatchet.step(retries=3)  # Runs in parallel with above
    async def fetch_lenders(self, context):
        ...
    
    @hatchet.step(parents=["fetch-application", "fetch-lenders"])
    async def evaluate_lenders(self, context):
        # Spawn parallel child workflows for each lender
        for lender_id in lender_ids:
            await context.spawn_workflow("lender-evaluation", {...})
```

### Running the Workflow Worker

```bash
cd backend
source venv/bin/activate
python -m app.workflows.matching_workflow
```

### Key Benefits

1. **Parallelization**: Each lender evaluated concurrently
2. **Retry Logic**: Automatic retries with backoff on transient failures
3. **Observability**: Built-in logging and tracing
4. **Durability**: Workflow state persisted across restarts

---

## Testing

```bash
cd backend
source venv/bin/activate

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_matching_engine.py -v
```

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./lender_matching.db` |
| `DEBUG` | Enable debug mode | `true` |
| `HATCHET_CLIENT_TOKEN` | Hatchet API token | - |

---

## License

MIT
