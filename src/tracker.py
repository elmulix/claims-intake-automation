"""One row per referral with its funnel status.

In production this is a shared spreadsheet the shop already knows how to use.
Here it is a CSV file so the prototype has no external dependencies.
"""
import csv
from pathlib import Path

STATUSES = ("received", "contacted", "appointment_booked", "vehicle_in")

COLUMNS = [
    "claim", "insurer", "customer", "phone", "email", "make", "model", "year",
    "plates", "status", "appointment", "review_flags",
]


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def upsert(rows: list[dict], row: dict) -> list[dict]:
    """Insert a referral, or update it if the claim number already exists."""
    for existing in rows:
        if existing["claim"] == row["claim"]:
            existing.update({k: v for k, v in row.items() if v})
            return rows
    rows.append(row)
    return rows


def funnel(rows: list[dict]) -> dict:
    """Counts per status, the numbers a manager reviews each week."""
    counts = {s: 0 for s in STATUSES}
    for r in rows:
        reached = STATUSES.index(r.get("status", "received"))
        for s in STATUSES[: reached + 1]:
            counts[s] += 1
    return counts
