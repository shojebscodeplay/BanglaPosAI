from datetime import datetime, timezone


def utcnow() -> datetime:
    """Current UTC time as a naive datetime (matches the DB's naive DateTime columns)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
