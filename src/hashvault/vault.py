import csv
import hashlib
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class HashRecord:
    id: int
    label: str
    source_type: str
    sha256: str
    created_at: str


class HashVault:
    def __init__(self, db_path: str | Path = "hashes.db") -> None:
        self.db_path = str(db_path)
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS hashes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    label TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def hash_text(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    @staticmethod
    def hash_file(file_path: str | Path, chunk_size: int = 65536) -> str:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")

        digest = hashlib.sha256()
        with Path(file_path).open("rb") as file:
            for chunk in iter(lambda: file.read(chunk_size), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def add_text(self, text: str, label: str | None = None) -> HashRecord:
        record_label = text[:32] if label is None else label
        return self._add_record(record_label, "text", self.hash_text(text))

    def add_file(
        self, file_path: str | Path, label: str | None = None
    ) -> HashRecord:
        path = Path(file_path)
        record_label = path.name if label is None else label
        return self._add_record(record_label, "file", self.hash_file(path))

    def _add_record(self, label: str, source_type: str, sha256: str) -> HashRecord:
        created_at = datetime.now(timezone.utc).isoformat()
        connection = sqlite3.connect(self.db_path)
        try:
            cursor = connection.execute(
                """
                INSERT INTO hashes (label, source_type, sha256, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (label, source_type, sha256, created_at),
            )
            connection.commit()
            record_id = cursor.lastrowid
        finally:
            connection.close()
        return HashRecord(record_id, label, source_type, sha256, created_at)

    def list_records(self) -> list[HashRecord]:
        connection = sqlite3.connect(self.db_path)
        try:
            rows = connection.execute(
                """
                SELECT id, label, source_type, sha256, created_at
                FROM hashes
                ORDER BY id DESC
                """
            ).fetchall()
        finally:
            connection.close()
        return [HashRecord(*row) for row in rows]

    def export_json(self, output_path: str | Path) -> Path:
        path = Path(output_path)
        records = [
            {
                "id": record.id,
                "label": record.label,
                "source_type": record.source_type,
                "sha256": record.sha256,
                "created_at": record.created_at,
            }
            for record in self.list_records()
        ]
        with path.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
            file.write("\n")
        return path

    def export_csv(self, output_path: str | Path) -> Path:
        path = Path(output_path)
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["id", "label", "source_type", "sha256", "created_at"]
            )
            writer.writerows(
                (
                    record.id,
                    record.label,
                    record.source_type,
                    record.sha256,
                    record.created_at,
                )
                for record in self.list_records()
            )
        return path
