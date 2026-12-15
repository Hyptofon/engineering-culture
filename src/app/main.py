"""HTTP-шар сервісу для заявок і перевірки живості."""

import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Request

from app import __version__, models
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import (
    REQUEST_ID_VAR,
    configure_logging,
    current_request_id,
    log_level_for_status,
    metrics,
)
from app.reports import router as reports_router
from app.storage import StorageFullError, storage
from app.summary import router as summary_router

logger = configure_logging()

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

logger.info(
    "service.start",
    extra={
        "event": "service.start",
        "app_name": settings.app_name,
        "app_env": settings.app_env,
    },
)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def observe_requests(request: Request, call_next):
    """Логує кожен HTTP-запит у JSON, рахує метрики та додає X-Request-ID."""
    request_id = uuid.uuid4().hex[:8]
    token = REQUEST_ID_VAR.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(500, duration_ms)
        logger.error(
            "request",
            extra={
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": 500,
                "duration_ms": duration_ms,
                "error": type(error).__name__,
            },
        )
        raise
    else:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(response.status_code, duration_ms)
        logger.log(
            log_level_for_status(response.status_code),
            "request",
            extra={
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        REQUEST_ID_VAR.reset(token)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, Any]:
    """Поточні лічильники запитів, помилок 5xx і p95 тривалості в памʼяті."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    q: str | None = None,
    sort: str = "created_at",
) -> list[Item]:
    if sort not in {"created_at", "-created_at"}:
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    query = (q or "").strip().casefold()
    if query:
        items = [item for item in items if query in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=sort.startswith("-"))


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    try:
        item = storage.add(payload)
    except StorageFullError as error:
        raise HTTPException(status_code=507, detail=str(error)) from error
    logger.info(
        "item.created",
        extra={
            "event": "item.created",
            "item_id": item.id,
            "request_id": current_request_id(),
        },
    )
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: models.ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item
