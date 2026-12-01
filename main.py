"""Run the intake pipeline on the sample referrals.

    python main.py

Reads every file in samples/, extracts the fields, records them in
output/tracker.csv, prints the first-contact message and the next free
appointment slots, and shows the funnel summary.
"""
from datetime import datetime
from pathlib import Path

from src import intake, messaging, scheduling, tracker

BASE = Path(__file__).parent
TRACKER = BASE / "output" / "tracker.csv"
BOOKING_LINK = "https://example.com/book"


def main() -> None:
    rows = tracker.load(TRACKER)

    for sample in sorted((BASE / "samples").glob("*.txt")):
        ref = intake.parse_referral(sample.read_text(encoding="utf-8"))
        row = ref.to_row()
        row["status"] = "received"
        rows = tracker.upsert(rows, row)

        print(f"\n{sample.name}: claim {ref.claim} | {ref.customer} | {ref.make} {ref.model}")
        if ref.review_flags:
            print("  Needs review:", ", ".join(ref.review_flags))
        print("  Message:", messaging.render(messaging.FIRST_CONTACT, ref, BOOKING_LINK))

    tracker.save(TRACKER, rows)

    slots = scheduling.available_slots(datetime.now(), booked=[], days=2)
    print("\nNext free slots:", ", ".join(s.strftime("%a %d %b %H:%M") for s in slots[:4]))
    print("Funnel:", tracker.funnel(rows))
    print(f"Tracker written to {TRACKER.relative_to(BASE)}")


if __name__ == "__main__":
    main()
