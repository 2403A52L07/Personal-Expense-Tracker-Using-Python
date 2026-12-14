"""Input validation helpers."""

from datetime import date
from decimal import Decimal, InvalidOperation


def amount_to_paise(value: str) -> int:
    """Convert a positive INR amount to paise without floating-point errors."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError("Amount must be a valid number, for example 125 or 125.50.") from None

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    paise = amount * 100
    if paise != paise.to_integral_value():
        raise ValueError("Amount can contain at most two decimal places.")
    return int(paise)


def validate_date(value: str) -> str:
    """Validate and return a date in YYYY-MM-DD format."""
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        raise ValueError("Date must be valid and use YYYY-MM-DD format.") from None


def validate_month(value: str) -> str:
    """Validate and return a month in YYYY-MM format."""
    try:
        parsed = date.fromisoformat(f"{value}-01")
    except (TypeError, ValueError):
        raise ValueError("Month must use YYYY-MM format, for example 2026-12.") from None
    return parsed.strftime("%Y-%m")
