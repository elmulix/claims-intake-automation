"""Customer contact messages.

Production sends an approved WhatsApp Business template through the official
Cloud API, with an email fallback and a reminder after 24 hours without reply.
The prototype only renders the text, it never sends anything.
"""

FIRST_CONTACT = (
    "Hello {first_name}, this is the repair shop assigned by {insurer} for "
    "claim {claim} ({make} {model}). Please choose a time to bring your vehicle "
    "for inspection: {booking_link}"
)

REMINDER = (
    "Hello {first_name}, we have not received your appointment for claim "
    "{claim} yet. You can book it here: {booking_link}"
)


def render(template: str, referral, booking_link: str) -> str:
    first_name = referral.customer.split()[0] if referral.customer else "there"
    return template.format(
        first_name=first_name,
        insurer=referral.insurer,
        claim=referral.claim,
        make=referral.make,
        model=referral.model,
        booking_link=booking_link,
    )
