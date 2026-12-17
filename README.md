# invoice-to-excel-ai
AI-powered FastAPI service that extracts invoice data and exports it to structured Excel files, with async Postgres, Redis rate limiting, and JWT auth.

# Invoice-to-Excel AI Service

An AI-powered FastAPI service that extracts data from invoices and converts them into structured Excel files. Built with async PostgreSQL, Redis-backed rate limiting, and JWT authentication.

## Features

- 🔐 **Authentication** — JWT-based user auth and session handling
- 📄 **Invoice Extraction** — Parses invoice documents and extracts structured data
- 📊 **Excel Export** — Converts extracted invoice data into downloadable `.xlsx` files
- 🚦 **Rate Limiting** — Redis-backed request throttling per user/API key
- 📈 **Usage Tracking** — Logs and reports API usage and cost per request
- 🩺 **Health Checks** — `/health`, `/health/db`, `/health/redis` endpoints for monitoring
- 📝 **Structured Logging** — Request-scoped logging with unique request IDs

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL (async via SQLAlchemy + asyncpg)
- **Cache / Rate Limiting:** Redis
- **Auth:** JWT (via `security.py`)
- **Package Manager:** [uv](https://github.com/astral-sh/uv)
- **Validation:** Pydantic (`schemas.py`)

## Project Structure

```
app/
├── main.py              # App entrypoint, lifespan, middleware, router registration
├── config.py            # App settings/configuration
├── db.py                # Database engine, session, and Base model
├── models.py            # SQLAlchemy ORM models
├── schemas.py           # Pydantic request/response schemas
├── security.py          # Auth & JWT logic
├── deps.py              # Shared FastAPI dependencies
├── ratelimit.py          # Rate limiting logic
├── redis_client.py       # Redis connection handling
├── quota.py              # Usage quota logic
├── cost.py                # Cost calculation for requests
├── usage_log.py           # Usage logging
├── extractor.py           # Invoice data extraction logic
├── excel_builder.py        # Builds Excel files from extracted data
├── logging_setup.py        # Logging configuration
└── routers/
    ├── auth.py            # Authentication endpoints
    ├── invoices.py         # Invoice upload/processing endpoints
    └── usage.py            # Usage/reporting endpoints
```

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL (running locally or via Docker)
- Redis (running locally or via Docker)
- [uv](https://github.com/astral-sh/uv) installed

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/invoice-to-excel-ai.git
   cd invoice-to-excel-ai
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Configure environment variables**

   Create a `.env` file in the project root:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/invoice_db
   REDIS_URL=redis://localhost:6379/0
   SECRET_KEY=your-secret-key-here
   ```

4. **Start services (if using Docker Compose for Postgres/Redis)**
   ```bash
   docker-compose up -d
   ```

5. **Run the application**
   ```bash
   uv run python -m uvicorn app.main:app --reload
   ```

6. **Open the API docs**

   Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger documentation.

## API Overview

| Endpoint             | Method | Description                          |
|-----------------------|--------|---------------------------------------|
| `/health`             | GET    | Basic service health check            |
| `/health/db`          | GET    | Database connectivity check           |
| `/health/redis`       | GET    | Redis connectivity check              |
| `/auth/...`           | —      | Authentication (register, login, etc.) |
| `/invoices/...`       | —      | Upload and process invoices           |
| `/usage/...`          | —      | View usage and cost reports           |

*(See `/docs` for the full, auto-generated endpoint list and request/response schemas.)*

## Development Notes

- Database tables are created automatically on startup via SQLAlchemy's `create_all` during the app's `lifespan`. For production, consider switching to [Alembic](https://alembic.sqlalchemy.org/) migrations for safer schema evolution.
- Make sure all models in `models.py` are imported before the app starts, so `Base.metadata` is aware of them.

## License

*(Add your license here — MIT, Apache 2.0, etc.)*

## Author

Built by **Samyam** as part of an AI engineering learning roadmap (FastAPI, RAG, agentic AI, MCP, tool calling).
