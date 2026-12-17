import logging
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from app.cost import estimate_cost
from app.models import UsageEvent

log = logging.getLogger("gateway.usage")

async def record_usage(
        db: AsyncSession,
        *,
        user_id: int,
        request_id: str,
        endpoint: str,
        model: str,
        tokens_in: int,
        tokens_out: int,
        latency_ms: int,
        cached: bool = False,
        cache_kind: str | None = None,
        saved_tokens : tuple[int,int] | None = None,   
) -> None:
    cost = Decimal("0")if cached else estimate_cost(model, tokens_in, tokens_out)
    saved = estimate_cost(model, *saved_tokens)if cached else Decimal("0")
    event = UsageEvent(
        user_id=user_id,
        request_id=request_id,
        endpoint=endpoint,
        model=model,
        input_tokens=0  if cached else tokens_in,
        output_tokens=0 if cached else tokens_out,
        cost_usd=cost,
        saved_usd=saved,
        latency_ms=latency_ms,
        cached=cached,
        cache_kind=cache_kind,
    )
    db.add(event)
    try:
        await db.commit()
    except Exception :
        await db.rollback()
        log.error("Failed to record usage event for user ", exc_info=True)