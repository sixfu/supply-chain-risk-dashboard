# Process Notes

## /onboard

**Learner:** Bill, supply chain manager. Building a hardware development dashboard fed by contract manufacturing data — a real work tool.

**Technical experience:** Beginner coder. No languages or frameworks specified. Likely first time using an AI coding agent.

**Learning goals:** Wants to leave with a repeatable process for building any working application. Longer-term goal: build a game someday.

**Creative sensibility:** Interested in games as a future direction. No strong aesthetic preferences surfaced — default to clean, professional UI.

**Prior SDD experience:** None. Typically dives straight into building without planning. First exposure to spec-driven development.

**Energy and engagement:** Practical and goal-oriented. Came in with a clear real-world use case. Got a little confused when asked about "informal" planning — keep language concrete and jargon-free throughout. Mentioned wanting to upload data at some point — worth revisiting in /scope to understand the data source and format.

## /scope

**How the idea evolved:** Bill arrived with a clear concept — inventory vs. shortages in dollars. Through conversation it expanded to include a 3-year monthly forecast view and a crisp executive filter (show only at-risk parts). The target audience sharpened to senior leadership with no supply chain background.

**Pushback received:** Scope cut was proposed (no live SAP connection, no login, no data editing, no historical view). Bill accepted all cuts without resistance — confirmed "read only from a file uploaded" directly.

**References that resonated:** Flieber (risk flags) and Klipfolio (5-second executive clarity) both clicked. Bill asked to combine them rather than pick one — strong signal he had a clear vision.

**Key formula surfaced:** Demand = Forecast × BOM Usage; Shortage = Demand − (On Hand + On Order); multiply by unit price for dollars. Positive = shortage (buy), negative = excess (consume). BOM usage clarified as per-assembly quantity from bill of materials.

**Deepening rounds:** 0 additional rounds — learner chose to proceed after mandatory questions. The shortage formula clarification in the final exchange was the key piece of new context.

**Active shaping:** Bill drove the direction throughout. He specified monthly time buckets unprompted, combined two reference examples rather than choosing one, and provided the exact shortage formula when asked. Passive only on scope cuts — accepted all without pushback.

## /prd

**What was added vs. scope:** Layout got fully defined — title, summary block (3 numbers), 36-month chart, breakdown table. E&O label replaced "Consume Inventory" — Bill introduced this term. Summary numbers split into two separate figures (shortage $ and E&O $). Weekly file refresh workflow confirmed.

**"What if" surprises:** Error state handling surfaced ("Refresh is incomplete") — Bill hadn't thought about this until asked. Column name mapping flagged as an open question for spec.

**Pushback / strong opinions:** Bill corrected action label from "Consume Inventory" to "Risk of E&O" — strong domain knowledge showing. Confirmed only risk parts visible — hard filter, no toggle.

**Scope guard moments:** 36-month per-part chart moved to "What We'd Add With More Time" — Bill confirmed the combined chart for all parts was enough for this build.

**Sample data:** Bill asked to create fake SAP data for building/testing — noted and included as a deliverable in "What We're Building."

**Deepening rounds:** 0 additional rounds — learner chose to proceed after mandatory questions.

**Active shaping:** Bill consistently drove specificity — introduced E&O terminology, split summary numbers, confirmed hard filter logic. Short answers throughout but each one was precise and decisive.

## /spec

**Stack decision:** Python + Streamlit. Bill accepted without pushback. Local only confirmed — no deployment needed. Single app.py file — right complexity for a beginner.

**Data model:** Wide format SAP file, 45 columns (9 static + 36 monthly forecast columns). On-hand and on-order are snapshots. Column names defined in spec are the source of truth.

**Architecture decisions:** Single-file app, no modules. Risk calculation in pandas. Plotly Express for charts. st.dataframe with Pandas Styler for color-coded table.

**What Bill was confident about:** Stack choice (accepted Streamlit without hesitation), column structure (confirmed snapshot format quickly), local-only deployment.

**What Bill deferred to agent:** All technical decisions — stack, file structure, chart type, data model. Bill's input was confirming direction, not proposing it.

**Deepening rounds:** 0 — learner chose to proceed immediately.

**Open issues carried forward:** Minimum threshold for risk, chart type (line+area vs bar), E&O gap sign display, column name mapping consistency.

## /checklist

**Build mode:** Autonomous with verification checkpoints every 3-4 items.
**Git:** Commit after each item.
**Comprehension checks:** N/A (autonomous).

**Sequencing rationale:** Data first (sample file), then environment (skeleton app), then inward from the edges — upload/validation, core math, filter, then each UI layer top to bottom. Full demo at step 9 before polish — Bill's idea, good instinct.

**Item count:** 11 items. Estimated 3-4 hours.

**Devpost planning:** Deferred to build time — Bill wanted to focus on the build first.

**Active shaping:** Bill added the end-to-end demo checkpoint at step 9 himself. Accepted all other sequencing without pushback. Chose autonomous mode decisively.

**Deepening rounds:** 0 — learner chose to proceed immediately after confirming the 11-item sequence.
