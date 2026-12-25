"""SQLite persistence for Ember."""
from __future__ import annotations

import json
import os
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any


def default_db_path() -> Path:
    return Path(os.environ.get("EMBER_DB", Path.home() / ".ember" / "ember.db")).expanduser()


class Store:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path).expanduser() if path else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                target_per_day INTEGER,
                target_per_week INTEGER,
                created TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY,
                habit_id INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
                checkin_date TEXT NOT NULL,
                UNIQUE(habit_id, checkin_date)
            );
        """)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def add_habit(self, name: str, *, per_day: int | None = None, per_week: int | None = None) -> sqlite3.Row:
        if not name.strip(): raise ValueError("habit name cannot be empty")
        if (per_day is None) == (per_week is None): raise ValueError("choose exactly one target")
        target = per_day if per_day is not None else per_week
        if target is None or target < 1: raise ValueError("target must be at least 1")
        cur = self.db.execute("INSERT INTO habits(name, target_per_day, target_per_week, created) VALUES (?, ?, ?, ?)", (name.strip(), per_day, per_week, date.today().isoformat()))
        self.db.commit()
        return self.get_habit(name)  # type: ignore[return-value]

    def get_habit(self, name: str) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM habits WHERE name = ?", (name,)).fetchone()

    def habits(self) -> list[sqlite3.Row]:
        return list(self.db.execute("SELECT * FROM habits ORDER BY name COLLATE NOCASE"))

    def remove(self, name: str) -> bool:
        cur = self.db.execute("DELETE FROM habits WHERE name = ?", (name,))
        self.db.commit()
        return cur.rowcount > 0

    def checkin(self, name: str, on: str | date | None = None) -> bool:
        habit = self.get_habit(name)
        if habit is None: raise KeyError(f"habit not found: {name}")
        day = on.isoformat() if isinstance(on, date) else (on or date.today().isoformat())
        date.fromisoformat(day)
        cur = self.db.execute("INSERT OR IGNORE INTO checkins(habit_id, checkin_date) VALUES (?, ?)", (habit["id"], day))
        self.db.commit()
        return cur.rowcount > 0

    def uncheck(self, name: str, on: str | date | None = None) -> bool:
        habit = self.get_habit(name)
        if habit is None: raise KeyError(f"habit not found: {name}")
        day = on.isoformat() if isinstance(on, date) else (on or date.today().isoformat())
        cur = self.db.execute("DELETE FROM checkins WHERE habit_id = ? AND checkin_date = ?", (habit["id"], day))
        self.db.commit()
        return cur.rowcount > 0

    def dates(self, name: str) -> set[date]:
        habit = self.get_habit(name)
        if habit is None: raise KeyError(f"habit not found: {name}")
        return {date.fromisoformat(r[0]) for r in self.db.execute("SELECT checkin_date FROM checkins WHERE habit_id = ?", (habit["id"],))}

    def export_data(self) -> dict[str, Any]:
        return {"version": 1, "habits": [{"name": h["name"], "per_day": h["target_per_day"], "per_week": h["target_per_week"], "created": h["created"], "checkins": sorted(d[0] for d in self.db.execute("SELECT checkin_date FROM checkins WHERE habit_id = ?", (h["id"],)))} for h in self.habits()]}

    def import_data(self, data: dict[str, Any]) -> int:
        count = 0
        for item in data.get("habits", []):
            existing = self.get_habit(item["name"])
            if existing:
                habit_id = existing["id"]
            else:
                cur = self.db.execute("INSERT INTO habits(name, target_per_day, target_per_week, created) VALUES (?, ?, ?, ?)", (item["name"], item.get("per_day"), item.get("per_week"), item.get("created", date.today().isoformat())))
                habit_id = cur.lastrowid
                count += 1
            for day in item.get("checkins", []):
                self.db.execute("INSERT OR IGNORE INTO checkins(habit_id, checkin_date) VALUES (?, ?)", (habit_id, day))
        self.db.commit()
        return count

    def __enter__(self) -> "Store": return self
    def __exit__(self, *_: object) -> None: self.close()
