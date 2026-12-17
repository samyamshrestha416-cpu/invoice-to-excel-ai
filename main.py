import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from google.genai import errors
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db import DbSession
from app.logging_setup import setup_logging
from app.redis_client import redis_client
from app.routers import auth, invoices, usage
# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import engine, Base
from app.routers import auth, invoices, usage


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the app starts up
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # (anything here runs on shutdown)

app = FastAPI(lifespan=lifespan)


setup_logging()
log = logging.getLogger("invoice.gateway")


app.include_router(auth.router)
app.include_router(invoices.router)
app.include_router(usage.router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    request.state.request_id = request_id
    start = time.perf_counter()

    response = await call_next(request)

    ms = int((time.perf_counter() - start) * 1000)
    response.headers["X-Request-ID"] = request_id
    log.info(
        "request",
        extra={
            "extra_data": {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": ms,
            }
        },
    )
    return response




def error_response(request: Request, status: int, kind: str, message: str, **extra):
    body = {
        "error": {
            "type": kind,
            "message": message,
            "request_id": getattr(request.state, "request_id", "unknown"),
            **extra,
        }
    }
    return JSONResponse(status_code=status, content=body)


HTTP_ERROR_TYPES = {
    400: "bad_request",
    401: "unauthorized",
    404: "not_found",
    409: "conflict",
    413: "file_too_large",
    415: "unsupported_media_type",
    422: "validation_error",
    429: "rate_limited",
    502: "bad_gateway",
    503: "service_unavailable",
}


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    kind = HTTP_ERROR_TYPES.get(exc.status_code, "http_error")
    response = error_response(request, exc.status_code, kind, str(exc.detail))
    response.headers.update(exc.headers or {})
    return response


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    details = [
        {"field": ".".join(str(p) for p in e["loc"]), "problem": e["msg"]}
        for e in exc.errors()
    ]
    return error_response(request, 422, "validation_error", "The request is not valid.", details=details)


@app.exception_handler(errors.APIError)
async def gemini_error_handler(request: Request, exc: errors.APIError):
    status = 429 if exc.code == 429 else 502
    log.error(
        "gemini error",
        extra={"extra_data": {"request_id": getattr(request.state, "request_id", "unknown"), "code": exc.code}},
    )
    return error_response(
        request, status, "upstream_error", "The AI provider returned an error. Please try again shortly."
    )


@app.exception_handler(Exception)
async def unexpected_handler(request: Request, exc: Exception):
    name = type(exc).__name__
    if "Connect" in name or "Timeout" in name:
        return error_response(request, 503, "provider_unreachable", "Cannot reach the AI provider right now.")
    log.error("unhandled error", exc_info=exc)
    return error_response(request, 500, "internal_error", "Something went wrong on our side.")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/health/db")
async def health_db(db: DbSession):
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"database": "ok"}


@app.get("/health/redis")
async def health_redis():
    try:
        await redis_client.ping()
    except Exception:
        raise HTTPException(status_code=503, detail="Redis unavailable")
    return {"redis": "ok"}