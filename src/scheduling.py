"""Appointment slots inside business hours with a daily intake cap."""
from datetime import datetime, time, timedelta

OPEN = time(9, 0)
CLOSE = time(17, 0)
SLOT_MINUTES = 60
DAILY_CAP = 6
WORKDAYS = {0, 1, 2, 3, 4, 5}  # Monday to Saturday


def available_slots(start: datetime, booked: list[datetime], days: int = 5) -> list[datetime]:
    slots = []
    day = start.date()
    while len({s.date() for s in slots}) < days:
        if day.weekday() in WORKDAYS:
            taken = [b for b in booked if b.date() == day]
            current = datetime.combine(day, OPEN)
            while current + timedelta(minutes=SLOT_MINUTES) <= datetime.combine(day, CLOSE):
                if current > start and current not in taken and len(taken) < DAILY_CAP:
                    slots.append(current)
                current += timedelta(minutes=SLOT_MINUTES)
        day += timedelta(days=1)
    return slots
