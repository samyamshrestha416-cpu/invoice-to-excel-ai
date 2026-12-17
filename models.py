from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Numeric, String, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

class User(Base):
    __tablename__ = "users"

    id : Mapped[int]= mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique = True , index = True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime
        (timezone=True), server_default=func.now()
    )
    invoices: Mapped[list["InvoiceJob"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
class InvoiceJob(Base):
    __tablename__ = "invoice_jobs"

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    filename: Mapped[str] = mapped_column(String(255))
    file_hash: Mapped[str] = mapped_column(String(64), index=True)
    vendor_name: Mapped[str] = mapped_column(String(255), default="Unknown Vendor")
    invoice_number: Mapped[str | None] = mapped_column(String(100), default=None)
    currency: Mapped[str] = mapped_column(String(10), default="USD")
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), default=Decimal("0.00")
    )
    extracted_json: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(String(100))
    input_tokens: Mapped[int] = mapped_column(default=0)
    output_tokens: Mapped[int] = mapped_column(default=0)
    cost_usd: Mapped[Decimal] = mapped_column(
        Numeric(12, 6), default=Decimal("0.000000")
    )
    cached: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    user: Mapped["User"] = relationship(back_populates="invoices")

class UsageEvent(Base):
    __tablename__ = "usage_events"
    __table_args__ = (Index("ix_usage_user_created", "user_id", "created_at"),)

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    request_id: Mapped[str] = mapped_column(String(16), index=True)
    endpoint: Mapped[str] = mapped_column(String(100))
    model:	Mapped[str]	=	mapped_column(String(100))
    input_tokens:	Mapped[int]	=	mapped_column(default=0)
    output_tokens:	Mapped[int]	=	mapped_column(default=0)
    cost_usd:	Mapped[Decimal]	=	mapped_column(Numeric(12,	6),	default=Decimal("0"))
    saved_usd:	Mapped[Decimal]	=	mapped_column(Numeric(12,	6),	default=Decimal("0"))
    latency_ms:	Mapped[int]	=	mapped_column(default=0)
    cached:	Mapped[bool]	=	mapped_column(Boolean,	default=False)
    cache_kind:	Mapped[str	|	None]	=	mapped_column(String(20),	default=None)
    created_at:	Mapped[datetime]	=	mapped_column(
        DateTime(timezone=True),	server_default=func.now()
    )