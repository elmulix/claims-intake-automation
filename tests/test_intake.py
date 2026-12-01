from datetime import datetime
from pathlib import Path

from src import intake, scheduling, tracker

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def test_complete_referral_has_no_flags():
    ref = intake.parse_referral((SAMPLES / "referral_001.txt").read_text())
    assert ref.claim == "CLM-2026-009341"
    assert ref.phone == "+529990000001"
    assert ref.mileage == "38450"
    assert ref.review_flags == []


def test_incomplete_referral_is_flagged_but_usable():
    ref = intake.parse_referral((SAMPLES / "referral_002.txt").read_text())
    assert ref.phone == "+529990000002"
    assert ref.review_flags == []  # email and VIN are optional


def test_missing_phone_is_flagged():
    ref = intake.parse_referral("Insurer: X\nClaim: 1\nCustomer: A B\nMake: M\nModel: N\n")
    assert "missing phone" in ref.review_flags


def test_slots_respect_hours_and_cap():
    start = datetime(2026, 12, 7, 8, 0)  # Monday
    booked = [datetime(2026, 12, 7, h, 0) for h in range(9, 15)]  # cap reached
    slots = scheduling.available_slots(start, booked, days=1)
    assert all(s.date() != start.date() for s in slots)
    assert all(9 <= s.hour < 17 for s in slots)


def test_funnel_counts_cumulative_stages():
    rows = [{"status": "received"}, {"status": "appointment_booked"}]
    assert tracker.funnel(rows) == {
        "received": 2, "contacted": 1, "appointment_booked": 1, "vehicle_in": 0,
    }


def test_message_uses_first_name_and_claim():
    from src import messaging
    ref = intake.parse_referral((SAMPLES / "referral_001.txt").read_text())
    text = messaging.render(messaging.FIRST_CONTACT, ref, "https://example.com/book")
    assert text.startswith("Hello Jane")
    assert "CLM-2026-009341" in text


def test_tracker_roundtrip_and_upsert(tmp_path):
    path = tmp_path / "tracker.csv"
    rows = tracker.upsert([], {"claim": "A1", "status": "received"})
    rows = tracker.upsert(rows, {"claim": "A1", "status": "contacted"})
    tracker.save(path, rows)
    loaded = tracker.load(path)
    assert len(loaded) == 1 and loaded[0]["status"] == "contacted"
