from decimal import Decimal

PRICES_PER_MILLION = {
    "gemini-3.5-flash-lite": (Decimal("0.0004"), Decimal("0.0004")),
}

MILLION = Decimal("1_000_000")

def estimate_cost(model:str , tokens_in : int , tokens_out: int) ->Decimal:
    prices_in , prices_out = PRICES_PER_MILLION.get(model, (Decimal("0.0"), Decimal("0.0")))
    return (Decimal(tokens_in) * prices_in + Decimal(tokens_out) * prices_out) / MILLION