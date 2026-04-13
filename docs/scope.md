# Supply Chain Risk Dashboard

## Idea
A read-only executive dashboard that ingests a SAP data export, filters to only at-risk parts (shortage or excess inventory), and shows the dollar gap with color-coded charts and action labels — designed for senior leadership who have no supply chain background.

## Who It's For
Senior leadership and decision-making teams who need to understand supply chain risk in seconds — without knowing supply chain terminology. Also used by Bill's team during live decision discussions to drive buy vs. burn-down calls.

## Inspiration & References
- **Flieber Demand Planning Dashboard** (https://www.flieber.com/blog/demand-planning-dashboards) — risk-flag approach: overstock warnings and shortage alerts surfaced automatically. Inspiration for the risk-filter logic.
- **Klipfolio Supply Chain KPI Templates** (https://www.klipfolio.com/resources/dashboard-examples/supply-chain) — 5-second executive clarity: dollar values front and center, red/yellow/green color logic, clean enough for a CFO to read instantly.

Design energy: Clean, professional, no jargon. Only what matters is visible. Numbers are rounded and consistent. Color does the talking.

## Goals
- Surface supply chain risk in dollars for parts that are either short or overstocked
- Enable a clear buy-vs-consume decision in a leadership meeting
- Eliminate noise — if a part is fine, it doesn't appear
- Be understandable to someone who has never heard the word "SKU"

## What "Done" Looks Like
A working web dashboard where Bill drops in a SAP CSV export, and the app:
1. Reads the file and runs the shortage formula
2. Filters to only parts with a risk (shortage or excess)
3. Displays a color-coded chart — monthly view across 36 months (3 years)
4. Shows each gap in dollars with an action label: **"Decision to Buy"** (red, shortage) or **"Consume Inventory"** (yellow/orange, excess)
5. Numbers are clean, rounded, and readable by a non-supply-chain executive at a glance

## Core Formula
```
Demand          = Forecast (finished goods units) × BOM Usage (parts per assembly)
Shortage        = Demand − (On Hand + On Order)
Shortage in $   = Shortage × Unit Price

Positive result → Shortage  → RED   → "Decision to Buy"
Negative result → Excess    → YELLOW/ORANGE → "Consume Inventory"
Zero / within range          → Not shown (filtered out)
```

## SAP Data Fields Used
| Field | Purpose |
|---|---|
| Part Number | Identifier |
| Part Description | Label in chart |
| Manufacturer Name | Context |
| Manufacturer Part Number | Context |
| BOM Usage | Multiplier for demand calculation |
| Lead Time | Context / informational |
| Unit Price | Dollar conversion |
| Forecast | Demand base |
| On Hand Quantity | Supply input |
| On Order Quantity | Supply input (open POs) |

## What's Explicitly Cut
- **Live SAP connection** — file drop only. No API, no live data sync. (Reason: massively reduces build complexity; file export is the real workflow anyway.)
- **User accounts / login** — single user, local tool. (Reason: not needed for hackathon scope.)
- **Editing data inside the dashboard** — read-only. (Reason: SAP is the system of record; the dashboard is for decisions, not data entry.)
- **Parts with no risk** — filtered out entirely. (Reason: the whole point is to remove noise and show only what requires a decision.)
- **Historical data view** — forward-looking 3-year forecast only. (Reason: leadership needs to decide what to do next, not review the past.)

## Loose Implementation Notes
- Web app (HTML/CSS/JavaScript or simple Python + web framework)
- File upload input for SAP CSV/Excel export
- Shortage formula calculated client-side or server-side from raw data
- Chart library (Chart.js or similar) for the monthly bar/line visualization
- Color logic: red bars = shortage, yellow/orange bars = excess, nothing = fine
- Dollar gap annotation on each flagged data point
- Action label overlay: "Decision to Buy" / "Consume Inventory"
- Keep the UI to a single screen — no navigation needed
