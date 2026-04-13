# Supply Chain Risk Dashboard — Product Requirements

## Problem Statement
Bill's supply chain team has critical inventory data in SAP — open purchase orders, on-hand stock, demand forecasts — but no way to quickly show senior leadership where the risks are in dollar terms. Every week, decisions about whether to buy more parts or draw down excess inventory happen without a clear visual of the gap. This dashboard fixes that: upload a SAP export, see only the parts that need a decision, understand the dollar impact in seconds.

## User Stories

### Epic: Data Loading

- As Bill, I want to upload a SAP data file so that the dashboard has data to work with.
  - [ ] When the dashboard opens with no data loaded, a clear upload area is visible on screen
  - [ ] I can select a CSV or Excel file from my computer and upload it
  - [ ] After upload, the dashboard processes the file and displays the risk view
  - [ ] If the file format is wrong or columns don't match, the dashboard shows "Refresh is incomplete"
  - [ ] Uploading a new file replaces the previous data (weekly refresh workflow)

### Epic: Risk Calculation

- As the dashboard, I need to calculate which parts are at risk so that only meaningful data is shown.
  - [ ] Demand is calculated as: Forecast × BOM Usage (per assembly)
  - [ ] Shortage is calculated as: Demand − (On Hand + On Order)
  - [ ] Dollar gap is calculated as: Shortage × Unit Price
  - [ ] Positive result = shortage risk → labeled "Decision to Buy" → displayed in red
  - [ ] Negative result = excess risk → labeled "Risk of E&O" → displayed in yellow/orange
  - [ ] Zero result (no gap) = part is excluded entirely from the dashboard
  - [ ] Parts with no risk are completely hidden — not shown anywhere on screen

### Epic: Summary View (SLT)

- As a senior leader, I want to see the total impact at a glance so that I understand the size of the problem without reading every row.
  - [ ] Dashboard title is displayed at the top of the page
  - [ ] Summary section shows: total count of unique at-risk parts
  - [ ] Summary section shows: total shortage risk in dollars (sum of all positive gaps × unit price)
  - [ ] Summary section shows: total E&O risk in dollars (sum of all negative gaps × unit price), displayed as a separate number from shortage
  - [ ] All dollar amounts are rounded and formatted cleanly (e.g. $1,245,000 not $1,244,983.47)

### Epic: 36-Month Chart

- As a senior leader or team member, I want to see demand vs. supply over time so that I understand when the gaps occur.
  - [ ] A combined chart shows all at-risk parts together across 36 monthly periods
  - [ ] The chart displays two lines or bar groups: Demand (Forecast × BOM Usage) and Supply (On Hand + On Order)
  - [ ] The gap between Demand and Supply is highlighted: red for shortage, yellow/orange for E&O
  - [ ] Chart covers 36 months (3 years) of monthly data
  - [ ] Only at-risk parts contribute to the chart — fine parts are excluded

### Epic: Breakdown Table (Team)

- As a team member, I want to see a row-by-row breakdown of at-risk parts so that I know exactly which parts need action.
  - [ ] Table appears below the chart
  - [ ] Each row shows: Part Number, Part Description, Manufacturer Name, Gap in Dollars, Action Label
  - [ ] Shortage rows are highlighted in red
  - [ ] E&O rows are highlighted in yellow/orange
  - [ ] Shortage and E&O rows are mixed together in one table — color distinguishes them
  - [ ] Only at-risk parts appear — parts with no gap are excluded
  - [ ] Dollar gaps are rounded and consistently formatted

## What We're Building

1. **Upload screen** — shown on first load; accepts CSV or Excel SAP export
2. **Error state** — "Refresh is incomplete" message when file format doesn't match
3. **Dashboard title** — displayed at top of page
4. **Summary block** — three numbers: total at-risk parts count, total shortage $ risk, total E&O $ risk
5. **36-month risk chart** — combined view of all at-risk parts; demand vs. supply; gaps colored red (shortage) or yellow/orange (E&O)
6. **Breakdown table** — one row per at-risk part; columns: Part #, Description, Manufacturer, Gap ($), Action (Decision to Buy / Risk of E&O); color-coded rows
7. **Risk filter logic** — parts with no gap are hidden from all views
8. **Sample SAP dataset** — fake data file matching the real SAP column format for building and testing

## What We'd Add With More Time

- Click on a part in the breakdown table to see its individual 36-month chart
- Sort or filter the breakdown table by column (e.g. sort by largest gap)
- Export the dashboard view as a PDF for sharing in meetings
- A "notes" field on each row where the team can add a short comment
- Color-coded severity tiers (e.g. gap > $1M = dark red vs. gap < $100K = light red)
- Month-by-month drill-down showing when a shortage is projected to begin

## Non-Goals

1. **No live SAP connection** — data comes from a weekly file upload only. Real-time sync is out of scope.
2. **No user accounts or login** — single-user local tool. Authentication is not needed.
3. **No data editing inside the dashboard** — read-only. SAP is the system of record.
4. **No historical view** — forward-looking 36-month forecast only. Past performance is not shown.
5. **No mobile optimization** — this is a desktop tool used in meeting rooms. Mobile layout is not a requirement.

## Open Questions

- **Column name mapping:** The SAP export column names may not match what the dashboard expects exactly (e.g. "On Hand Qty" vs "OnHandQuantity"). This needs to be confirmed when the real or fake data file is created. Must resolve before /spec.
- **Chart library choice:** What charting library to use (Chart.js, D3, etc.) — decision for /spec.
- **Negative gap display:** E&O gap — should it display as a negative number (e.g. -$45,000) or as a positive with a label (e.g. $45,000 E&O risk)? Recommend positive with label for executive clarity. Confirm before /spec.
- **What counts as "at risk":** Is any positive shortage, no matter how small (e.g. $1), shown as a risk? Or is there a minimum threshold? Consider for /spec.
