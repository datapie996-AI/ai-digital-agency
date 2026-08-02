from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from nexus.memory.models import Business, BusinessStatus


class BusinessRepository:
    """SQLite-backed repository for persisting businesses across Nexus employees."""

    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = Path(db_path or "data/business_repository.sqlite3")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    def _initialize_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS businesses (
                    business_id TEXT PRIMARY KEY,
                    business_name TEXT NOT NULL,
                    business_category TEXT,
                    address TEXT,
                    phone TEXT,
                    website TEXT,
                    email TEXT,
                    provider TEXT,
                    provider_business_id TEXT,
                    status TEXT NOT NULL,
                    metadata TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.commit()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create(self, business: Business) -> Business:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO businesses (
                    business_id, business_name, business_category, address, phone, website, email,
                    provider, provider_business_id, status, metadata, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    business.business_id,
                    business.business_name,
                    business.business_category,
                    business.address,
                    business.phone,
                    business.website,
                    business.email,
                    business.provider,
                    business.provider_business_id,
                    business.status.value,
                    json.dumps(business.metadata or {}),
                    self._serialize_dt(business.created_at),
                    self._serialize_dt(business.updated_at),
                ),
            )
            connection.commit()
        return business

    def get_by_id(self, business_id: str) -> Optional[Business]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM businesses WHERE business_id = ?",
                (business_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_business(row)

    def list_all(self) -> list[Business]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM businesses ORDER BY created_at DESC").fetchall()
        return [self._row_to_business(row) for row in rows]

    def search_by_status(self, status: BusinessStatus | str) -> list[Business]:
        normalized_status = status.value if isinstance(status, BusinessStatus) else status
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM businesses WHERE status = ? ORDER BY created_at DESC",
                (normalized_status,),
            ).fetchall()
        return [self._row_to_business(row) for row in rows]

    def update_status(self, business_id: str, status: BusinessStatus | str) -> Optional[Business]:
        normalized_status = status.value if isinstance(status, BusinessStatus) else status
        now = self._utc_now()
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE businesses SET status = ?, updated_at = ? WHERE business_id = ?",
                (normalized_status, self._serialize_dt(now), business_id),
            )
            connection.commit()
        if cursor.rowcount == 0:
            return None
        return self.get_by_id(business_id)

    def update(self, business: Business) -> Optional[Business]:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE businesses
                SET business_name = ?, business_category = ?, address = ?, phone = ?, website = ?,
                    email = ?, provider = ?, provider_business_id = ?, status = ?, metadata = ?,
                    updated_at = ?
                WHERE business_id = ?
                """,
                (
                    business.business_name,
                    business.business_category,
                    business.address,
                    business.phone,
                    business.website,
                    business.email,
                    business.provider,
                    business.provider_business_id,
                    business.status.value,
                    json.dumps(business.metadata or {}),
                    self._serialize_dt(business.updated_at or self._utc_now()),
                    business.business_id,
                ),
            )
            connection.commit()
        if cursor.rowcount == 0:
            return None
        return self.get_by_id(business.business_id)

    def delete(self, business_id: str) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM businesses WHERE business_id = ?", (business_id,))
            connection.commit()
        return cursor.rowcount > 0

    def upsert(self, business: Business) -> Business:
        existing = self.get_by_id(business.business_id)
        if existing is None:
            return self.create(business)
        return self.update(business) or business

    def _row_to_business(self, row: sqlite3.Row) -> Business:
        metadata = json.loads(row["metadata"] or "{}") if row["metadata"] else {}
        return Business(
            business_id=row["business_id"],
            business_name=row["business_name"],
            business_category=row["business_category"],
            address=row["address"],
            phone=row["phone"],
            website=row["website"],
            email=row["email"],
            provider=row["provider"],
            provider_business_id=row["provider_business_id"],
            status=BusinessStatus(row["status"]),
            metadata=metadata,
            created_at=self._parse_dt(row["created_at"]),
            updated_at=self._parse_dt(row["updated_at"]),
        )

    @staticmethod
    def _serialize_dt(value: datetime) -> str:
        return value.astimezone(timezone.utc).isoformat()

    @staticmethod
    def _parse_dt(value: str) -> datetime:
        return datetime.fromisoformat(value)

    @staticmethod
    def _utc_now() -> datetime:
        return datetime.now(timezone.utc)
