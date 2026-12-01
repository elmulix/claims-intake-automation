"""Extract structured fields from an insurer repair referral.

The production version reads PDF attachments from a shared mailbox and uses an
LLM for extraction. This prototype parses the text layer with simple rules so
it runs offline, and flags anything missing or suspicious for human review.
"""
import re
from dataclasses import asdict, dataclass, field

FIELDS = {
    "insurer": "Insurer",
    "policy": "Policy",
    "claim": "Claim",
    "adjuster": "Adjuster",
    "customer": "Customer",
    "phone": "Phone",
    "email": "Email",
    "make": "Make",
    "model": "Model",
    "year": "Year",
    "color": "Color",
    "plates": "Plates",
    "vin": "VIN",
    "mileage": "Mileage",
}

REQUIRED = ("insurer", "claim", "customer", "phone", "make", "model")


@dataclass
class Referral:
    insurer: str = ""
    policy: str = ""
    claim: str = ""
    adjuster: str = ""
    customer: str = ""
    phone: str = ""
    email: str = ""
    make: str = ""
    model: str = ""
    year: str = ""
    color: str = ""
    plates: str = ""
    vin: str = ""
    mileage: str = ""
    review_flags: list = field(default_factory=list)

    def to_row(self) -> dict:
        row = asdict(self)
        row["review_flags"] = "; ".join(self.review_flags)
        return row


def normalize_phone(raw: str) -> str:
    """Return an E.164-style Mexican number, or '' if it cannot be normalized."""
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 10:
        return "+52" + digits
    if len(digits) == 12 and digits.startswith("52"):
        return "+" + digits
    return ""


def parse_referral(text: str) -> Referral:
    values = {}
    for key, label in FIELDS.items():
        match = re.search(rf"^{label}:[ \t]*(.*)$", text, re.MULTILINE)
        values[key] = match.group(1).strip() if match else ""

    ref = Referral(**values)

    for key in REQUIRED:
        if not getattr(ref, key):
            ref.review_flags.append(f"missing {key}")

    if ref.phone:
        normalized = normalize_phone(ref.phone)
        if normalized:
            ref.phone = normalized
        else:
            ref.review_flags.append("phone format")

    if ref.vin and len(ref.vin) != 17:
        ref.review_flags.append("VIN length")

    if ref.email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", ref.email):
        ref.review_flags.append("email format")

    ref.mileage = re.sub(r"[^\d]", "", ref.mileage)
    return ref
