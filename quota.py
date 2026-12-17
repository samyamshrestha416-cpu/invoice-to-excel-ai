import logging
from datetime import datetime, timedelta ,timezone
from fastapi import HTTPException
from app.config import settings
from app.redis_client import redis_client

log = logging.getLogger("invoice.quota")

def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")

def _seconds_until_reset() ->int:
    now = datetime.now(timezone.utc)
    tomorrow = (now + timedelta(days=1)).replace(hour=0, minute = 0, second = 0, microsecond = 0)
    return int((tomorrow - now).total_seconds())

def _keys(user_id: int) -> tuple[str, str]:
    date = _today()
    request_key = f"quota:requests:{user_id}:{date}" #hoe much reqest user made today
    token_key = f"quota:tokens:{user_id}:{date}"#how much token has usre used tiday
    return request_key, token_key

async def get_usage_today(user_id: int) -> tuple[int, int]:
    request_key, token_key = _keys(user_id)
    request_count = await redis_client.get(request_key)
    token_count = await redis_client.get(token_key)
    return int(request_count or 0), int(token_count or 0)

async def enforce_quota(user_id:int) ->None:
    try: 
        request_count, token_count = await get_usage_today(user_id)
    except Exception:
        log.error("quota check failed, allowing request", exc_info=True)
        return
    if request_count >= settings.daily_request_limit or token_count >= settings.daily_token_limit:
        raise HTTPException(
            status_code=429,
            detail="Daily quota exceeded",
            headers={"Retry-After": str(_seconds_until_reset())},
        )

async def charge_quota(user_id:int, tokens:int)->None:
    request_key, token_key = _keys(user_id)
    try:
        async with redis_client.pipeline(transaction=True) as pipe:

            pipe.incr(request_key)
            pipe.expire(request_key, 172800)  # 2 days in seconds
            pipe.incrby(token_key, tokens)
            pipe.expire(token_key, 172800)  # 2 days in seconds
            await pipe.execute()
    except Exception:
        log.error("could not charge quota", exc_info=True)