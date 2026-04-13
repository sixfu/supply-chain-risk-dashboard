# Supply Chain Risk Dashboard — Technical Spec

## Stack

| Tool | Purpose | Version | Docs |
|---|---|---|---|
| Python | Language | 3.11+ | https://docs.python.org/3/ |
| Streamlit | Web UI + file upload | 1.56+ | https://docs.streamlit.io |
| Pandas | Data processing + formula math | Latest | https://pandas.pydata.org/docs/ |
| Plotly Express | Color-coded interactive charts | Latest | https://plotly.com/python/plotly-express/ |
| openpyxl | Read Excel (.xlsx) files | Latest | https://openpyxl.readthedocs.io |

**Why this stack:** Streamlit turns a Python script into a working web app with zero HTML/CSS/JavaScript knowledge. The entire dashboard is one Python file. File upload, data tables, and charts are all built-in. Pandas handles all the shortage formula math on the SAP data. Plotly gives color-coded interactive charts with minimal code.

## Runtime & Deployment

- **Runs locally** on Bill's laptop
- Start command: `streamlit run app.py`
- Opens automatically in browser at `http://localhost:8501`
- Stop with `Ctrl+C` in the terminal
- No internet connection required after install
- No API keys, no accounts, no deployment needed

**To install dependencies:**
```
pip install streamlit pandas plotly openpyxl
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   app.py (Streamlit)                 │
│                                                      │
│  1. FILE UPLOAD                                      │
│     st.file_uploader() → pandas reads CSV/Excel     │
│              ↓                                       │
│  2. RISK CALCULATION ENGINE                          │
│     For each part:                                   │
│     Demand = Forecast_month × BOM_Usage             │
│     Shortage = Demand − (On_Hand + On_Order)        │
│     Gap $ = Shortage × Unit_Price                   │
│     Filter: keep only parts where any gap ≠ 0       │
│              ↓                                       │
│  3. DASHBOARD RENDER                                 │
│     ├── Title                                        │
│     ├── Summary block (3 numbers)                    │
│     ├── 36-month Plotly chart                        │
│     └── Breakdown table (color-coded rows)           │
└─────────────────────────────────────────────────────┘
         ↑
  data/sample_data.xlsx
  (fake SAP data for testing)
```

## Component 1: File Upload

**Implements:** `prd.md > Data Loading`

### st.file_uploader Widget
- Displayed when the app first loads
- Accepts `.csv` and `.xlsx` file types
- Label: "Upload SAP Export"
- Docs: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader

### File Parsing
- If `.csv`: `pandas.read_csv(uploaded_file)`
- If `.xlsx`: `pandas.read_excel(uploaded_file)` using openpyxl engine
- Docs: https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html

### Column Validation
- After reading the file, check that all required columns exist (see Data Model section for full list)
- If any required column is missing: display `st.error("Refresh is incomplete")` and stop rendering
- If all columns present: proceed to Risk Calculation

## Component 2: Risk Calculation Engine

**Implements:** `prd.md > Risk Calculation`

### Demand Calculation
For each row (part) and each of the 36 forecast months:
```
Demand_YYYY_MM = Forecast_YYYY_MM × BOM_Usage
```

### Shortage Calculation
For each part and each month:
```
Shortage_YYYY_MM = Demand_YYYY_MM − (On_Hand_Qty + On_Order_Qty)
Gap_$_YYYY_MM    = Shortage_YYYY_MM × Unit_Price
```
- Positive Gap $ → Shortage → "Decision to Buy" → RED
- Negative Gap $ → Excess → "Risk of E&O" → YELLOW/ORANGE
- Zero → no risk → excluded

### Risk Classification Per Part
Each part gets a **total gap** across all 36 months (sum of all monthly Gap_$ values):
- If total gap > 0: part is classified as **Shortage** (even if some months are fine)
- If total gap < 0: part is classified as **Risk of E&O**
- If total gap = 0: part is **excluded from all views**

### Risk Filter
After classification, keep only rows where total gap ≠ 0.
All downstream views (summary, chart, table) use this filtered dataset only.

## Component 3: Summary Block

**Implements:** `prd.md > Summary View (SLT)`

### Three Summary Numbers
Displayed prominently at the top using `st.metric()` or `st.columns()`:

1. **Total At-Risk Parts** — count of rows in filtered dataset
2. **Shortage Risk $** — sum of all positive monthly Gap_$ values across all at-risk parts
3. **E&O Risk $** — sum of absolute values of all negative monthly Gap_$ values across all at-risk parts

### Formatting
All dollar values formatted as: `${:,.0f}` (e.g. $1,245,000)
Numbers rounded — no decimals shown.

## Component 4: 36-Month Risk Chart

**Implements:** `prd.md > 36-Month Chart`

### Chart Type
Plotly Express grouped bar chart or line+area chart.
- X-axis: 36 month labels (2026-01 through 2028-12)
- Y-axis: Dollar value
- Two series:
  - **Total Demand** (sum of Demand_$ across all at-risk parts per month) — shown as a line
  - **Total Supply** (sum of (On_Hand_Qty + On_Order_Qty) × Unit_Price across all at-risk parts) — flat line, constant across all months
- Gap fill between lines:
  - Red fill where Demand > Supply (shortage months)
  - Yellow/orange fill where Supply > Demand (E&O months)

### Chart Display
```python
st.plotly_chart(fig, use_container_width=True)
```
Docs: https://plotly.com/python-api-reference/generated/plotly.express.bar.html

## Component 5: Breakdown Table

**Implements:** `prd.md > Breakdown Table (Team)`

### Columns Displayed
| Column | Source | Format |
|---|---|---|
| Part_Number | Raw data | As-is |
| Part_Description | Raw data | As-is |
| Manufacturer_Name | Raw data | As-is |
| Gap_$ | Calculated total gap across 36 months | $1,245,000 |
| Action | Derived from gap sign | "Decision to Buy" or "Risk of E&O" |

### Color Coding
Use `st.dataframe()` with Pandas Styler to apply row colors:
- Shortage rows (gap > 0): red background (`#FFD6D6`)
- E&O rows (gap < 0): yellow/orange background (`#FFF3CD`)
Docs: https://docs.streamlit.io/develop/api-reference/data/st.dataframe

### Sort Order
Table sorted by absolute value of Gap_$ descending — largest dollar risk at the top.

## Data Model

### Sample Data File: `data/sample_data.xlsx`

**45 total columns** — 9 static fields + 36 monthly forecast columns.

#### Static Columns (9)
| Column Name | Type | Example | Notes |
|---|---|---|---|
| Part_Number | string | `MC-10045` | Unique identifier |
| Part_Description | string | `Capacitor 100uF` | Display label |
| Manufacturer_Name | string | `Murata` | Contract manufacturer |
| Manufacturer_Part_Number | string | `GRM21BR61A106KE18L` | Mfr reference |
| BOM_Usage | number | `4` | Units per finished assembly |
| Lead_Time_Days | number | `45` | Informational only |
| Unit_Price | number | `0.85` | USD per part |
| On_Hand_Qty | number | `1200` | Snapshot today |
| On_Order_Qty | number | `800` | Total open POs today |

#### Monthly Forecast Columns (36)
```
Forecast_2026_01, Forecast_2026_02, ..., Forecast_2026_12
Forecast_2027_01, Forecast_2027_02, ..., Forecast_2027_12
Forecast_2028_01, Forecast_2028_02, ..., Forecast_2028_12
```
Each value = number of finished goods units forecast for that month.

#### Sample Data Requirements
- **~15–20 rows** of fake parts
- Mix of outcomes:
  - ~6 shortage parts (Decision to Buy) — demand clearly exceeds supply
  - ~6 E&O parts (Risk of E&O) — supply clearly exceeds demand
  - ~4 healthy parts — gap = 0 (these should NOT appear in the dashboard)
- Variety of dollar magnitudes (small gaps ~$5K, medium ~$100K, large ~$500K+)
- Use realistic part numbers, descriptions, and manufacturer names from the electronics/hardware supply chain world

## File Structure

```
Project1/
├── app.py                      # Main Streamlit app — entire dashboard
├── data/
│   └── sample_data.xlsx        # Fake SAP data for building and testing
├── requirements.txt            # Python dependencies
├── docs/
│   ├── learner-profile.md
│   ├── scope.md
│   ├── prd.md
│   └── spec.md                 # This file
└── process-notes.md            # Hackathon learning journal
```

### `app.py` Section Order
```python
# 1. Imports
# 2. Page config (title, layout)
# 3. File uploader
# 4. Column validation → "Refresh is incomplete" if fail
# 5. Risk calculation engine
# 6. Summary block (st.metric x3)
# 7. 36-month Plotly chart
# 8. Breakdown table (st.dataframe with color styling)
```

## Key Technical Decisions

1. **Single file app (`app.py`)** — everything in one file. No folders, no modules, no routing. Right level of complexity for a beginner build in 3-4 hours. Tradeoff: harder to maintain at scale, but not relevant here.

2. **Wide format SAP data (36 forecast columns per row)** — one row per part, 36 monthly forecast columns. Matches how SAP BOM/MRP data typically exports to Excel. Tradeoff: more columns to validate, but simpler to process in pandas (one row = one part).

3. **Total gap aggregation for table** — the breakdown table shows total gap across all 36 months, not worst single month. This gives leadership the full dollar exposure picture. Tradeoff: masks timing of risk (which month it hits). Per-month drill-down is in "What We'd Add With More Time" in the PRD.

## Dependencies & External Services

No external services. Fully local. Install once with pip:

```
pip install streamlit pandas plotly openpyxl
```

Save to `requirements.txt`:
```
streamlit>=1.56.0
pandas
plotly
openpyxl
```

No API keys. No accounts. No internet needed to run.

## Open Issues

1. **Minimum risk threshold** — `prd.md` open question: should a $1 gap count as a risk? Recommend setting a minimum threshold (e.g. only show parts where `abs(total gap $) > $1,000`) to avoid noise. Decide before build starts.

2. **Chart type** — grouped bar vs. line+area fill for the 36-month view. A line+area fill is more visually compelling for showing the gap. A bar chart is simpler to build. Recommend line+area for demo quality; fall back to bar if it causes build issues.

3. **E&O gap display sign** — `prd.md` open question: show E&O gap as negative (e.g. `-$45,000`) or positive with label (`$45,000 Risk of E&O`)? Recommend showing as positive with the action label doing the work — less confusing for a non-supply-chain audience.

4. **Column name mapping** — the exact column names in `data/sample_data.xlsx` must match what `app.py` expects. The names defined in this spec are the source of truth. Do not rename them during build without updating both the data file and the app code.
