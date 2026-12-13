import hashlib
import sqlite3
from contextlib import closing
from typing import Protocol
from uuid import uuid4

import pandas as pd
from app.schemas.contracts import Profile


class Catalog(Protocol):
    def publish(self, scope: str, profile: Profile, raw: bytes, frame: pd.DataFrame) -> str: ...
    def lookup(self, scope: str, key: str) -> Profile: ...
    def save_labels(self, scope: str, profile: Profile) -> None: ...
    def original(self, scope: str, key: str) -> tuple[str, bytes]: ...
    def load(self, scope: str, key: str) -> pd.DataFrame: ...


class Local:
    def __init__(self, root):
        self.root = root
        for folder in ("processed", "uploads"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        self.db = root / "catalog.sqlite"
        with closing(sqlite3.connect(self.db)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS datasets(id TEXT PRIMARY KEY, scope TEXT, profile TEXT)"
            )

    def publish(self, scope, profile, raw, frame):
        key = uuid4().hex
        original = self.root / "uploads" / key
        projection = self.root / "processed" / f"{key}.parquet"
        try:
            original.write_bytes(raw)
            frame.to_parquet(projection, index=False)
            profile.id = key
            with closing(sqlite3.connect(self.db)) as db, db:
                db.execute(
                    "INSERT INTO datasets VALUES(?,?,?)", (key, scope, profile.model_dump_json())
                )
        except Exception:
            original.unlink(missing_ok=True)
            projection.unlink(missing_ok=True)
            raise
        return key

    def lookup(self, scope, key):
        with closing(sqlite3.connect(self.db)) as db:
            row = db.execute(
                "SELECT profile FROM datasets WHERE scope=? AND id=?", (scope, key)
            ).fetchone()
        if not row:
            raise LookupError("Dataset unavailable in this browser session.")
        return Profile.model_validate_json(row[0])

    def save_labels(self, scope, profile):
        with closing(sqlite3.connect(self.db)) as db, db:
            updated = db.execute(
                "UPDATE datasets SET profile=? WHERE scope=? AND id=?",
                (profile.model_dump_json(), scope, profile.id),
            )
            if not updated.rowcount:
                raise LookupError

    def original(self, scope, key):
        profile = self.lookup(scope, key)
        try:
            with (self.root / "uploads" / profile.id).open("rb") as source:
                raw = source.read(5_000_001)
        except FileNotFoundError:
            raise LookupError from None
        if len(raw) > 5_000_000 or hashlib.sha256(raw).hexdigest() != profile.digest:
            raise LookupError
        return profile.name, raw

    def load(self, scope, key):
        p = self.lookup(scope, key)
        return pd.read_parquet(self.root / "processed" / f"{p.id}.parquet")
