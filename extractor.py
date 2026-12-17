import asyncio
import hashlib
import json
import logging
import random

from google import genai
from google.genai import errors, types

from app.config import settings
from app.redis_client import redis_client
from app.schemas import InvoiceData

log = logging.getLogger("Invoice.extractor")

client = genai.Client(api_key=settings.gemini_api_key)

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
}
EXTRACTION_PROMPT = (
    "You	are	a	meticulous	accounting	data-entry	specialist.	"
    "Extract	every	detail	and	every	line	item	from	the	attached	invoice	or	receipt.	"
    "Ensure	all	numbers	are	accurate,	do	not	invent	missing	fields,	and	convert	dates	to	YYYY-MM-DD	where	possible."
)

#It hashes file bytes into a 64-character SHA3-256 fingerprint,
#  used to detect duplicate invoice uploads for caching.
def compute_file_hash(file_bytes:bytes)-> str:
    return hashlib.sha3_256(file_bytes).hexdigest()

def make_invoice_cache_key(user_id: int , file_hash:str) ->str:
    return f"invoice:exact:{user_id}:{settings.default_model}:{file_hash}"
#for checking if cache or not and red it
async def get_cached_invoice(key:str) -> dict | None:
    try:
        raw = await redis_client.get(key)
        return json.loads(raw) if raw else None
    except Exception:
        log.error("invoice cache read failed", exc_info=True)
        return None
#for saving cache with expiry
async def set_cached_invoice(key:str, payload: dict) -> None:
    try:
        await redis_client.set(key,	json.dumps(payload),	ex=settings.cache_ttl_seconds )
    except Exception:
        log.error("invoice cache write failed", exc_info=True)

#decide whether an error is worth retrying
def _is_temporary(exc: Exception) -> bool:
    if	isinstance(exc,	errors.APIError):
        return	exc.code	in	(429,	500,	503)
    name = type(exc).__name__
    return	"Connect"	in	name	or	"Timeout"	in	name

# main extraction
async def extract_invoice_from_bytes(
        file_bytes: bytes, mime_type:str
) -> tuple[InvoiceData, int , int]:
    file_part = types.Part.from_bytes(data = file_bytes, mime_type= mime_type)
    config = types.GenerateContentConfig(
        temperature=0,
        response_mime_type="application/json",
        response_schema=InvoiceData,
    )
    for attempt in range(settings.max_retries):
        try:
            response = await client.aio.models.generate_content(
                model = settings.default_model,
                contents=[file_part, EXTRACTION_PROMPT],
                config = config,
            )
            invoice = response.parsed
            if invoice is None:
                invoice	=	InvoiceData.model_validate_json(response.text	or	"")
            usage= response.usage_metadata
            tokens_in = (usage.prompt_token_count or 0)if usage else 0
            tokens_out = (usage.candidates_token_count or 0)if usage else 0

            return invoice, tokens_in, tokens_out
        except Exception as exc:
            if attempt == settings.max_retries - 1 or not _is_temporary(exc):
                raise
            wait = 2 ** attempt + random.random()
            log.warning(f"temporary	error	({type(exc).__name__}),	retrying	in	{wait:.1f}s")
            await asyncio.sleep(wait)
    raise RuntimeError("Invoice extractio failed after all retries")
        


    

