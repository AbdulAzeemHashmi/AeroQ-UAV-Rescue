"""SQLAlchemy declarative base and common column types."""

from datetime import datetime, timezone
from sqlalchemy import JSON, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase

# Use JSONB on PostgreSQL and standard JSON on SQLite for unit tests.
JSONVariant = JSON().with_variant(JSONB(), "postgresql")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Declarative base for all AeroQ ORM models."""

    type_annotation_map = {
        dict: JSONVariant,
        list: JSONVariant,
        datetime: DateTime(timezone=True),
    }
