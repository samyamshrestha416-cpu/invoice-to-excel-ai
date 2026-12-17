import math
import logging

from fastapi import Request,Depends,HTTPException,Response
from redis import client

from app.config import settings
from app.deps import CurrentUser
from app.redis_client import redis_client

log = logging.getLogger("gateway.ratelimit")

Token_Bucket_Lua = """
local capacity = tonumber(ARGV[1])
local refil = tonumber(ARGV[2])
local cost = tonumber(ARGV[3])

local t = redis.call("TIME")

local now = tonumber(t[1]) + tonumber(t[2]) / 1000000

local data = redis.call("HMGET", KEYS[1], "tokens", "ts")
local tokens = tonumber(data[1])
local last = tonumber(data[2])

if tokens == nil then
    tokens = capacity
    last = now
end

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * refil)

local allowed = 0

local retry_after = 0

if tokens >= cost then
    allowed = 1
    tokens = tokens - cost
else
    retry_after = math.ceil((cost - tokens) / refil)
end

redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now)
redis.call("EXPIRE", KEYS[1], math.ceil(capacity / refil * 2))

return { allowed, tostring(tokens), tostring(retry_after) }
"""
bucket_script = redis_client.register_script(Token_Bucket_Lua)

async def take_token(key :str, capacity: int , per_minute: int , cost: int = 1):
    refil_per_second = per_minute / 60
    allowed, tokens, retry_after = await bucket_script(keys=[key], args=[capacity, refil_per_second, cost],)

    return bool(allowed), float(tokens), float(retry_after)

async def limit_by_user(response: Response, user: CurrentUser ):

    key = f"rl:user:{user.id}"#rl = ratelimit
    try:
        allowed, tokens, retry_after = await take_token(
            key, settings.rate_limit_capacity, settings.rate_limit_per_minute
        )
    except Exception:
        log.error("rate limiter unavailable, allowing request",exc_info=True)
        return 
    response.headers["X-RateLimit-Limit"] = str(int(tokens))
    if not allowed:
        wait = math.ceil(retry_after)
        raise HTTPException(status_code=429, detail="Rate limit exceeded", headers={"Retry-After": str(wait),})

async def limit_by_ip(request: Request):
    ip = request.client.host if request.client else "unknown"
    key = f"rl:login:{ip}"
    try:
        allowed, _, retry_after = await take_token(
            key, settings.login_rate_capacity, settings.login_rate_per_minute
        )
    except Exception:
        log.error("login rate limiter unavailable, allowing request",exc_info=True)
        return
    if not allowed:
        raise HTTPException(status_code=429, detail="Login rate limit exceeded", headers={"Retry-After": str(math.ceil(retry_after)),})