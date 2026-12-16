"""Access to Week 1 data.

Real measurements go in data/measured/*.csv (templates are provided).
Until a file has rows, the analysis falls back to data/synthetic/*.csv,
which is generated from the default table by scripts/w1_data.py and is
clearly labelled as a placeholder in every output."""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from .config import ROOT

MEASURED = ROOT / "data" / "measured"
SYNTHETIC = ROOT / "data" / "synthetic"

TEMPLATES = {
    "entrance_timestamps": ["date", "observer", "gate", "arrival_time"],
    "entrance_counts_5min": ["date", "observer", "gate", "interval_start", "count"],
    "cafeteria_service": ["date", "observer", "customer", "arrival_time", "service_start", "service_end"],
    "library_occupancy": ["date", "observer", "time", "occupied_seats", "total_seats"],
    "lab_occupancy": ["date", "observer", "lab", "time", "busy_computers", "total_computers"],
}


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if any(v.strip() for v in r.values() if v)]


def load(name: str) -> tuple[list[dict], str]:
    """Return (rows, source) with source 'measured' or 'synthetic placeholder'."""
    rows = read_rows(MEASURED / f"{name}.csv")
    if rows:
        return rows, "measured"
    return read_rows(SYNTHETIC / f"{name}.csv"), "synthetic placeholder"


def to_minutes(hhmmss: str) -> float:
    """'08:03:27' -> minutes since midnight."""
    fmt = "%H:%M:%S" if hhmmss.count(":") == 2 else "%H:%M"
    t = datetime.strptime(hhmmss.strip(), fmt)
    return t.hour * 60 + t.minute + t.second / 60


def hhmmss(minutes: float) -> str:
    s = int(round(minutes * 60))
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def write_rows(path: Path, header: list[str], rows: list[list]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
