# Build Checklist

## Build Preferences

- **Build mode:** Autonomous
- **Comprehension checks:** N/A (autonomous mode)
- **Git:** Commit after each item with message: "Complete step N: [title]"
- **Verification:** Yes — checkpoints every 3-4 items. Agent pauses, summarizes what was built, learner confirms things look right before continuing.
- **Check-in cadence:** N/A (autonomous mode)

## Checklist

- [x] **1. Project setup + sample data file**
  Spec ref: `spec.md > File Structure` and `spec.md > Data Model > Sample Data File`
  What to build: Create the project file structure (`app.py`, `requirements.txt`, `data/` folder). Write `requirements.txt` with streamlit, pandas, plotly, openpyxl. Create `data/sample_data.xlsx` with all 45 columns (9 static + 36 monthly forecast columns named exactly as defined in spec). Populate with 15–20 rows: ~6 shortage parts, ~6 E&O parts, ~4 healthy parts (zero gap). Use realistic electronics/hardware supply chain part numbers, descriptions, and manufacturer names. Vary dollar magnitudes: small (~$5K gap), medium (~$100K), large (~$500K+).
  Acceptance: `data/sample_data.xlsx` exists and opens in Excel showing all 45 column headers exactly as named in the spec. Rows contain a realistic mix of shortage, E&O, and healthy parts.
  Verify: Open `data/sample_data.xlsx` in Excel. Confirm column headers match the spec exactly. Confirm at least one row where Demand > (On_Hand_Qty + On_Order_Qty) × BOM_Usage and at least one where Supply > Demand.

- [x] **2. Skeleton Streamlit app**
  Spec ref: `spec.md > Runtime & Deployment` and `spec.md > File Structure > app.py Section Order`
  What to build: Create `app.py` with: imports (streamlit, pandas, plotly), page config (`st.set_page_config(page_title="Supply Chain Risk Dashboard", layout="wide")`), and a title (`st.title("Supply Chain Risk Dashboard")`). Nothing else — just enough to prove the environment works.
  Acceptance: Running `streamlit run app.py` opens a browser window at localhost:8501 showing the dashboard title. No errors in the terminal.
  Verify: Run `streamlit run app.py` in the terminal. Confirm the browser opens and shows the title "Supply Chain Risk Dashboard" on a clean page.

- [x] **3. File upload + column validation**
  Spec ref: `spec.md > Component 1: File Upload`
  What to build: Add `st.file_uploader("Upload SAP Export", type=["csv","xlsx"])` below the title. When a file is uploaded: read it with pandas (CSV → `pd.read_csv()`, Excel → `pd.read_excel()`). Check that all 45 required columns exist. If any column is missing: display `st.error("Refresh is incomplete")` and stop (use `st.stop()`). If all columns present: display `st.success("File loaded successfully — [N] parts found")` where N is the row count.
  Acceptance: Uploading `data/sample_data.xlsx` shows the success message with correct row count. Uploading a file with missing columns shows "Refresh is incomplete" and nothing else renders below it.
  Verify: Upload `data/sample_data.xlsx` — confirm success message appears. Create a test file with one column removed, upload it — confirm "Refresh is incomplete" appears and no other content renders.

- [x] **4. Risk calculation engine**
  Spec ref: `spec.md > Component 2: Risk Calculation Engine`
  What to build: After successful file load, add the calculation logic in pandas. For each of the 36 forecast month columns: `Demand_YYYY_MM = Forecast_YYYY_MM × BOM_Usage`. For each month: `Shortage_YYYY_MM = Demand_YYYY_MM − (On_Hand_Qty + On_Order_Qty)`. For each month: `Gap_$_YYYY_MM = Shortage_YYYY_MM × Unit_Price`. Calculate `Total_Gap_$` per part = sum of all 36 monthly Gap_$ values. Classify each part: Total_Gap_$ > 0 → "Decision to Buy", Total_Gap_$ < 0 → "Risk of E&O". Add a `Action` column with the label. Add a `Risk_Type` column: "Shortage" or "EOE". Display the raw calculated DataFrame temporarily using `st.dataframe(df)` so the math can be verified before moving on.
  Acceptance: The displayed DataFrame shows correct Demand, Shortage, Gap_$, Total_Gap_$, Action, and Risk_Type columns. Parts with high forecast relative to supply show positive Total_Gap_$. Parts with excess supply show negative Total_Gap_$. Dollar values look reasonable given unit prices and quantities in the sample data.
  Verify: Check 2–3 rows manually. Pick a shortage part: multiply its BOM_Usage × one month's Forecast, subtract (On_Hand_Qty + On_Order_Qty), multiply by Unit_Price. Confirm the calculated value matches what's in the DataFrame.

- [x] **5. Risk filter**
  Spec ref: `spec.md > Component 2: Risk Calculation Engine > Risk Filter`
  What to build: Filter the DataFrame to keep only rows where `abs(Total_Gap_$) > 1000` (minimum threshold — any gap under $1,000 is treated as no risk). Store this as `df_risk`. Remove the temporary `st.dataframe(df)` from step 4. Add a temporary `st.write(f"At-risk parts: {len(df_risk)}")` to confirm the filter is working. Healthy parts (gap = 0 or < $1,000 absolute) must not appear anywhere in the dashboard.
  Acceptance: `df_risk` contains only shortage and E&O parts. The ~4 healthy parts from the sample data are excluded. The count shown matches the expected number of at-risk parts.
  Verify: Note how many shortage and E&O parts are in `data/sample_data.xlsx`. Confirm the count displayed matches. Confirm healthy parts do not appear.

- [x] **6. Summary block**
  Spec ref: `spec.md > Component 3: Summary Block`
  What to build: Remove the temporary `st.write()` from step 5. Add three `st.metric()` widgets in a 3-column layout using `st.columns(3)`: (1) "At-Risk Parts" = `len(df_risk)`, (2) "Shortage Risk $" = sum of all positive monthly Gap_$ values across shortage parts, formatted as `f"${value:,.0f}"`, (3) "E&O Risk $" = sum of absolute values of all negative monthly Gap_$ values across E&O parts, formatted as `f"${value:,.0f}"`. Shortage Risk $ and E&O Risk $ are separate numbers — do not combine them.
  Acceptance: Three metric boxes appear at the top of the page. Numbers are rounded (no decimals). Shortage $ and E&O $ are separate boxes. Values are plausible given the sample data.
  Verify: Manually add up the expected shortage dollar total from the sample data. Confirm the displayed number matches (rounded). Confirm E&O total is also correct.

- [x] **7. 36-month risk chart**
  Spec ref: `spec.md > Component 4: 36-Month Risk Chart`
  What to build: Below the summary block, add a Plotly chart using `st.plotly_chart(fig, use_container_width=True)`. The chart shows two lines across all 36 months: (1) **Total Demand line** = sum across all at-risk parts of (Forecast_YYYY_MM × BOM_Usage × Unit_Price) for each month — varies month by month. (2) **Total Supply line** = sum across all at-risk parts of ((On_Hand_Qty + On_Order_Qty) × Unit_Price) — flat constant across all months. Color the gap area between the lines: red fill where Demand > Supply (shortage months), yellow/orange fill where Supply > Demand (E&O months). X-axis: 36 month labels (2026-01 through 2028-12). Y-axis: dollar value, formatted with commas. Add a chart title: "Demand vs. Supply — At-Risk Parts (36-Month Forecast)".
  Acceptance: Chart appears below the summary block. Two lines visible. Gap area between lines is color-coded (red for shortage months, yellow/orange for E&O months). X-axis shows month labels. Y-axis shows dollar values. Chart fills the full width of the page.
  Verify: Look at the chart and confirm the visual story matches the data — months where demand clearly exceeds supply should show red fill, months where supply exceeds demand should show yellow/orange. Hover over a point and confirm the dollar value is plausible.

- [x] **8. Breakdown table**
  Spec ref: `spec.md > Component 5: Breakdown Table`
  What to build: Below the chart, add a section header `st.subheader("At-Risk Parts Breakdown")`. Display a styled DataFrame using `st.dataframe()` with pandas Styler. Show only these columns: Part_Number, Part_Description, Manufacturer_Name, Total_Gap_$ (formatted as $1,245,000), Action. Apply row background colors using pandas Styler: shortage rows (Action = "Decision to Buy") → red (`#FFD6D6`), E&O rows (Action = "Risk of E&O") → yellow/orange (`#FFF3CD`). Sort by `abs(Total_Gap_$)` descending — largest dollar risk at the top. Display Total_Gap_$ as positive values with dollar formatting for both shortage and E&O rows (the Action label tells the story, not the sign).
  Acceptance: Table appears below the chart. Shows only the 5 specified columns. Shortage rows have red background, E&O rows have yellow/orange background. Sorted largest gap first. Dollar values are formatted cleanly (no decimals, comma separators, $ sign).
  Verify: Confirm the largest dollar gap appears in the first row. Confirm red/yellow color coding is correct by cross-referencing the Action column. Confirm no healthy parts appear in the table.

- [x] **9. Full end-to-end demo with sample data**
  Spec ref: `prd.md > What We're Building` (all items 1–8)
  What to build: No new code. Run the complete app with `data/sample_data.xlsx` and walk through the full user flow from start to finish: upload file → see success message → see summary numbers → see 36-month chart → see breakdown table. Verify every acceptance criterion from prd.md is met. Fix any issues found before proceeding to polish.
  Acceptance: All prd.md acceptance criteria are satisfied end-to-end: upload works, "Refresh is incomplete" shows on bad files, summary shows 3 correct numbers, chart shows demand vs. supply with color-coded gaps, table shows at-risk parts only with correct colors and action labels, healthy parts are excluded everywhere.
  Verify: Upload `data/sample_data.xlsx` and confirm the full dashboard renders correctly. Then test the error state: upload a bad file and confirm "Refresh is incomplete" appears. Screenshot both states.

- [x] **10. Polish — formatting and layout**
  Spec ref: `spec.md > Component 3: Summary Block` (formatting notes) and `spec.md > Architecture Overview`
  What to build: Clean up the full app layout. (1) Ensure all dollar values are consistently formatted as `$1,245,000` (no decimals, comma separators, $ prefix). (2) Add visual spacing between sections using `st.divider()` or `st.markdown("---")`. (3) Add a brief subtitle below the main title: `st.caption("Upload your SAP export to view at-risk parts only.")`. (4) Make sure the upload area is prominent — move it to a sidebar using `st.sidebar` if it improves the layout. (5) Review the page at full screen and confirm it looks clean enough to show in a leadership meeting.
  Acceptance: No raw numbers without formatting. Sections are visually separated. The page looks clean and professional at full screen. Dollar amounts are rounded and consistent throughout.
  Verify: Run the app, upload the sample file, and take a screenshot. Would you be comfortable showing this to your VP right now? If yes, it's done.

- [ ] **11. Submit your project to Devpost**
  Spec ref: `prd.md > What We're Building` (the core submission story)
  What to build: (1) Create a GitHub repository for the project. Initialize git in the project folder, add all files, create the first commit, push to GitHub. (2) Go to Devpost and create a new submission. (3) Write the project name: "Supply Chain Risk Dashboard". (4) Write the tagline: "Upload your SAP data — see only the parts that need a decision, in dollars, in seconds." (5) Write the project description using `docs/scope.md` and `docs/prd.md` as source material: what it does, who it's for, what problem it solves, what you built and learned. (6) Add "Built with" tags: Python, Streamlit, Pandas, Plotly. (7) Take 2–3 screenshots of the working app: the upload screen, the full dashboard with sample data, and the breakdown table. Upload them to the image gallery. (8) Upload the `docs/` folder artifacts (scope.md, prd.md, spec.md, checklist.md) as supporting documents. (9) Add the GitHub repo link. (10) Review and submit.
  Acceptance: Submission is live on Devpost with project name, tagline, description, built-with tags, screenshots showing the working dashboard, docs artifacts, and GitHub repo link. All required fields are complete.
  Verify: Open your Devpost submission page. Confirm the green "Submitted" badge appears. Read the project description aloud — would someone who has never heard of this project understand what it does and why it matters?
