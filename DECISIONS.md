# Design Decisions

This document captures key design decisions made during development.

---

## Lender Requirements Prioritization

### Criteria Implemented (by priority)

| Criterion | Lenders | Priority | Notes |
|-----------|---------|----------|-------|
| FICO Score | All 5 | **High** | Core credit metric |
| Time in Business | All 5 | **High** | Risk indicator |
| Loan Amount Range | All 5 | **High** | Program eligibility |
| PayNet Score | 4 of 5 | **High** | Business credit |
| Geographic Restrictions | 3 of 5 | **High** | State exclusions |
| Industry Restrictions | All 5 | **High** | Sector exclusions |
| Bankruptcy History | 4 of 5 | **Medium** | Credit events |
| Homeownership | 2 of 5 | **Medium** | Stability indicator |
| US Citizenship | 2 of 5 | **Medium** | Eligibility |
| Equipment Age | 2 of 5 | **Medium** | Asset value |

### Not Implemented (Simplifications)

| Feature | Reason |
|---------|--------|
| CDL Requirements | Trucking-specific, requires additional form fields |
| Operating Truck Count | Industry-specific |
| Equipment Condition Details | Too granular for MVP |
| Financial Statement Upload | Requires document processing |

---

## Architecture Decisions

### 1. Extensible Criteria System

**Decision**: Use `ProgramCriterion` table with `criteria_type`, `operator`, `value` fields.

**Why**: Allows adding new criteria without database migrations. Each evaluator is a pluggable function in `matching_engine.py`.

```python
CRITERIA_EVALUATORS = {
    "fico_score": _evaluate_fico_score,
    "paynet_score": _evaluate_paynet_score,
    # Add new criteria here
}
```

### 2. Fit Score Calculation

**Decision**: Base score of 50 + margin points (capped at 100).

**Why**: 
- 50 = "meets minimum requirements"
- Higher scores reward exceeding minimums
- Enables meaningful ranking between eligible lenders

### 3. SQLite Default for Development

**Decision**: Default to SQLite, PostgreSQL via env var.

**Why**: Zero-setup development experience. Production uses PostgreSQL for concurrency.

### 4. Hatchet for Workflow Orchestration

**Decision**: Use Hatchet SDK for parallel lender evaluation.

**Why**:
- Native parallelization (each lender evaluates concurrently)
- Built-in retry with exponential backoff
- Step dependencies for aggregation
- Observability and durability

---

## Hatchet Workflow Design

### Parallelization Strategy

```
fetch_application ─┬─→ evaluate_lenders ─→ aggregate ─→ save
fetch_lenders ────┘      (spawns 5 parallel child workflows)
```

### Retry Configuration

| Step | Retries | Timeout | Rationale |
|------|---------|---------|-----------|
| fetch_application | 3 | 30s | DB read, recoverable |
| fetch_lenders | 3 | 30s | DB read, recoverable |
| evaluate_lenders | 2 | 2m | Computation, less retry |
| aggregate_results | 2 | 30s | In-memory, fast |
| save_results | 3 | 30s | DB write, recoverable |

---

## What I Would Add With More Time

### High Priority

1. **Full Hatchet Integration** - Connect workflow to actual DB operations
2. **User Authentication** - JWT-based auth
3. **Audit Logging** - Track policy changes
4. **Rate Limiting** - Protect API

### Medium Priority

5. **Visual Policy Editor** - Drag-and-drop rule builder
6. **Batch Application Import** - CSV/Excel upload
7. **Email Notifications** - Match completion alerts
8. **Analytics Dashboard** - Match rate trends

### Nice to Have

9. **PDF Policy Parser** - Auto-extract criteria from lender docs
10. **Multi-tenancy** - Support multiple brokers
11. **Docker Production Config** - Full deployment setup

---

## Technical Debt

1. **No DB Migrations** - Using `create_all()` directly
2. **Limited Error Handling** - Could be more granular
3. **Hardcoded Seed Data** - Could load from JSON/YAML

---

## Assumptions Made

1. Single guarantor per application (model supports multiple)
2. US-only operations (US states, USD)
3. Equipment finance focus (not general business loans)
4. English-only interface
5. Manual policy entry (no PDF parsing)
