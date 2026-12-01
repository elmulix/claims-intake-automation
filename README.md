# Insurance Claims Intake Automation for Collision Repair Shops

A reference design and working prototype for turning insurer repair referrals into booked appointments, built from a real Fractional CTO engagement with a multi-location collision repair business in Mexico.

> **Confidentiality.** The client, insurers, locations, people, volumes, margins and pricing are not disclosed. Every name, phone number, claim and vehicle in this repository is synthetic.

## The business problem

Collision repair shops that work with insurers receive repair referrals (a PDF per claim) by email. Each one is a car the insurer has already approved, which makes it revenue the shop has already won. In practice:

- Referrals arrive in a shared mailbox and are retyped by hand.
- Nobody owns the follow-up, so customers are called late or not at all.
- There is no record of which referrals turned into a vehicle in the shop.

The result is that a meaningful share of referrals never converts, and management cannot see how many or why.

## The approach

Start with the smallest change that recovers that revenue, measure it in one location, then scale. No new ERP and no replacement of the shop's own order system.

| Step | What happens | Who does it |
|---|---|---|
| 1. Intake | Read the referral, extract customer, policy, claim and vehicle data | Automation + AI extraction |
| 2. Review | Flag missing or suspicious fields for a person to confirm | Front desk, 1 minute per referral |
| 3. Contact | Send an approved WhatsApp template, remind after 24 h, email fallback | Automation |
| 4. Booking | Customer picks a slot inside business hours, with a daily intake cap | Customer, self-service |
| 5. Tracking | One row per referral: received → contacted → booked → vehicle in | Automation |
| 6. Dashboard | Weekly funnel by insurer for management | Automation |

```mermaid
flowchart LR
    A[Insurer email<br/>with PDF referral] --> B[Extraction<br/>LLM + validation]
    B --> C{Fields OK?}
    C -- no --> D[Human review]
    D --> E
    C -- yes --> E[Tracker<br/>one row per claim]
    E --> F[WhatsApp template<br/>+ 24 h reminder]
    F --> G[Self-service booking<br/>9:00–17:00, daily cap]
    G --> E
    E --> H[Weekly funnel<br/>dashboard]
```

### Design decisions

- **Low-code orchestration** (n8n) instead of custom services, so the shop can adjust messages and insurers without a developer.
- **A spreadsheet as the tracker**, because the team already uses one; it can be replaced later without changing the flow.
- **Human in the loop for doubtful fields**, so the AI speeds people up without sending a wrong message to a customer.
- **Official WhatsApp Business Cloud API with approved templates**, plus a privacy notice under Mexico's personal data protection law before any message is sent.
- **Pilot in one location, with a go/no-go gate** based on conversion before rolling out to the larger site.

### What gets measured

- Referrals received per week, by insurer
- Time from referral to first contact
- Contact → booking and booking → vehicle-in conversion
- Fields corrected by a person (extraction quality)

## The prototype

This repository contains a dependency-free Python version of the core flow, so the logic can be read, tested and demonstrated without any accounts or API keys.

```
src/intake.py      field extraction and validation flags
src/tracker.py     one row per claim, funnel counts
src/messaging.py   first contact and reminder templates (renders only, never sends)
src/scheduling.py  slots inside business hours with a daily cap
samples/           synthetic referrals
tests/             unit tests
```

```bash
python main.py          # runs the pipeline on samples/ and writes output/tracker.csv
python -m pytest -q     # runs the tests
```

Every push runs lint, tests on Python 3.11–3.13 with a coverage gate, and a container build; version tags (`v*`) publish the image to GitHub Container Registry and create a release. A step-by-step classroom guide in Spanish is in [`docs/CICD-GUIA.md`](docs/CICD-GUIA.md).

In production, the text parser in `src/intake.py` is replaced by an LLM extraction step over the PDF, and each module maps to an n8n workflow (mailbox trigger, Google Sheets, WhatsApp Cloud API, booking tool).

## Author

**Alberto López Cardoza**, Technology Executive and Fractional CTO.
[LinkedIn](https://www.linkedin.com/in/albertolopezcardoza)

## License

MIT
