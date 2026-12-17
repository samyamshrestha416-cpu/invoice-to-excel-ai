
from decimal import Decimal
from pydantic import BaseModel, Field , model_validator , ConfigDict ,EmailStr
from datetime import datetime , date


#uv	run	python	-c	"from	app.schemas	import	ChatRequest;	print('ok')"
class UserCreate(BaseModel):
    email : EmailStr
    password : str = Field(min_length=8 , max_length=128)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id  : int
    email :EmailStr
    created_at : datetime

class Token(BaseModel):
    access_token : str
    token_type : str = "bearer"
#description le gemini lai padna help garxa
class InvoiceLineItem(BaseModel):
    description: str = Field(description="Item	or	service	name/description")
    quantity:	Decimal	=	Field(default=Decimal("1"),	description="Quantity	purchased")
    unit_price:	Decimal	=	Field(
        default=Decimal("0.00"),	description="Price	per	single	unit	before	tax"
	)
    tax_rate_percent: Decimal | None = Field(
        default = None, description = "Tax percentage if listed per item"
    )
    line_total:	Decimal	=	Field(description="Total	amount	for	this	line	item")

class InvoiceData(BaseModel):
    vendor_name : str =	Field(description="Name	of	the	company	or	seller	issuing	the	invoice")
    vendor_address:	str	|	None	=	Field(default=None,	description="Seller	address	if	present")
    vendor_tax_id:	str	|	None	=	Field(
		default=None,	description="VAT,	GST,	PAN,	or	EIN	number	if	present"
	)
    customer_name:	str	|	None	=	Field(default=None,	description="Billed	customer	or	company	name")
    invoice_number:	str	|	None	=	Field(default=None,	description="Invoice	or	receipt	ID	number")
    invoice_date:	str	|	None	=	Field(default=None,	description="Invoice	issue	date	(YYYY-MM-DD)")
    due_date:	str	|	None	=	Field(default=None,	description="Payment	due	date	(YYYY-MM-DD)")
    payment_terms:	str	|	None	=	Field(default=None,	description="Payment	terms	if	stated")
    currency:	str	=	Field(default="USD",	description="3-letter	ISO	currency	code")
    subtotal:	Decimal	=	Field(default=Decimal("0.00"),	description="Subtotal	before	tax/discounts")
    tax_amount:	Decimal	=	Field(default=Decimal("0.00"),	description="Total	tax	amount")
    discount_amount:	Decimal	=	Field(default=Decimal("0.00"),	description="Total	discount	amount")
    total_amount:	Decimal	=	Field(description="Final	grand	total	amount	payable")
    notes:	str	|	None	=	Field(default=None,	description="Additional	notes	or	instructions")
    line_items:	list[InvoiceLineItem]	=	Field(
		default_factory=list,	description="Every	itemized	row	on	the	invoice"
	)

class	InvoiceJobOut(BaseModel):
    model_config	=	ConfigDict(from_attributes=True)
    id:	int
    filename:	str
    vendor_name:	str
    invoice_number:	str	|	None
    currency:	str
    total_amount:	Decimal
    model:	str
    input_tokens:	int
    output_tokens:	int
    cost_usd:	Decimal
    cached:	bool
    created_at:	datetime

class DayUsage(BaseModel):
    day: date
    requests : int
    token : int
    cost_usd : float

class QuotaStatus(BaseModel):
    requests_used : int
    requests_limit : int
    tokens_used: int
    tokens_limit : int
    resets_in_seconds: int

class UsageSummary(BaseModel):
    days: int
    requests: int
    cached_request: int
    cache_hit_rate: float
    input_tokens: int
    output_tokens: int
    cost_usd : float
    saved_usd : float
    model_latency_p50_ms:	float	|	None
    model_latency_p95_ms:	float	|	None
    cache_latency_p50_ms:	float	|	None
    per_day:list[DayUsage]
    quota_today:QuotaStatus