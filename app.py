import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

REQUIRED_COLUMNS = [
    'Part_Number', 'Part_Description', 'Manufacturer_Name', 'Manufacturer_Part_Number',
    'BOM_Usage', 'Lead_Time_Days', 'Unit_Price', 'On_Hand_Qty', 'On_Order_Qty',
    'Forecast_2026_01', 'Forecast_2026_02', 'Forecast_2026_03', 'Forecast_2026_04',
    'Forecast_2026_05', 'Forecast_2026_06', 'Forecast_2026_07', 'Forecast_2026_08',
    'Forecast_2026_09', 'Forecast_2026_10', 'Forecast_2026_11', 'Forecast_2026_12',
    'Forecast_2027_01', 'Forecast_2027_02', 'Forecast_2027_03', 'Forecast_2027_04',
    'Forecast_2027_05', 'Forecast_2027_06', 'Forecast_2027_07', 'Forecast_2027_08',
    'Forecast_2027_09', 'Forecast_2027_10', 'Forecast_2027_11', 'Forecast_2027_12',
    'Forecast_2028_01', 'Forecast_2028_02', 'Forecast_2028_03', 'Forecast_2028_04',
    'Forecast_2028_05', 'Forecast_2028_06', 'Forecast_2028_07', 'Forecast_2028_08',
    'Forecast_2028_09', 'Forecast_2028_10', 'Forecast_2028_11', 'Forecast_2028_12',
]

# Page config
st.set_page_config(page_title="Supply Chain Risk Dashboard", layout="wide")

# Sidebar — file uploader
with st.sidebar:
    st.header("Data Upload")
    uploaded_file = st.file_uploader("Upload SAP Export", type=["csv", "xlsx"])
    st.caption("Upload your weekly SAP export to refresh the dashboard.")

# Title
st.title("Supply Chain Risk Dashboard")
st.caption("Supply chain risk summary — at-risk parts only, in dollars.")

if uploaded_file is not None:
    if uploaded_file.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing_columns:
        st.error("Refresh is incomplete")
        st.stop()
    else:
        FORECAST_COLS = [col for col in REQUIRED_COLUMNS if col.startswith('Forecast_')]

        # Calculate demand, shortage, and gap for each month
        for col in FORECAST_COLS:
            month = col.replace('Forecast_', '')  # e.g. '2026_01'
            df[f'Demand_{month}'] = df[col] * df['BOM_Usage']
            df[f'Shortage_{month}'] = df[f'Demand_{month}'] - (df['On_Hand_Qty'] + df['On_Order_Qty'])
            df[f'Gap_$_{month}'] = df[f'Shortage_{month}'] * df['Unit_Price']

        # Total gap across all 36 months
        gap_dollar_cols = [f'Gap_$_{col.replace("Forecast_", "")}' for col in FORECAST_COLS]
        df['Total_Gap_$'] = df[gap_dollar_cols].sum(axis=1)

        # Classify each part
        df['Action'] = df['Total_Gap_$'].apply(
            lambda x: 'Decision to Buy' if x > 0 else ('Risk of E&O' if x < 0 else 'No Risk')
        )
        df['Risk_Type'] = df['Total_Gap_$'].apply(
            lambda x: 'Shortage' if x > 0 else ('EOE' if x < 0 else 'Healthy')
        )

        # Filter to only at-risk parts (gap > $1,000 or < -$1,000)
        df_risk = df[df['Total_Gap_$'].abs() > 1000].copy()

        # Sidebar status — shown after calculation so counts are available
        st.sidebar.caption(f"{len(df)} parts loaded · {len(df_risk)} at risk")

        # --- SUMMARY BLOCK ---
        st.subheader("Risk Summary")
        st.markdown("---")

        # Calculate summary numbers
        total_at_risk = len(df_risk)

        shortage_parts = df_risk[df_risk['Risk_Type'] == 'Shortage']
        eoe_parts = df_risk[df_risk['Risk_Type'] == 'EOE']

        # Sum all positive monthly gap dollars for shortage parts
        shortage_gap_cols = [f'Gap_$_{col.replace("Forecast_", "")}' for col in FORECAST_COLS]
        shortage_total = shortage_parts[shortage_gap_cols].clip(lower=0).sum().sum()

        # Sum absolute values of all negative monthly gap dollars for E&O parts
        eoe_total = eoe_parts[shortage_gap_cols].clip(upper=0).abs().sum().sum()

        # Display three metric boxes
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("At-Risk Parts", total_at_risk)
        with col2:
            st.metric("Shortage Risk $", f"${shortage_total:,.0f}")
        with col3:
            st.metric("E&O Risk $", f"${eoe_total:,.0f}")

        # --- 36-MONTH RISK CHART ---
        st.markdown("---")
        st.subheader("Demand vs. Supply — At-Risk Parts (36-Month Forecast)")

        # Build month labels
        months = [col.replace('Forecast_', '').replace('_', '-') for col in FORECAST_COLS]

        # Total Demand across all at-risk parts per month (in dollars)
        demand_by_month = []
        for col in FORECAST_COLS:
            month_key = col.replace('Forecast_', '')
            demand_col = f'Demand_{month_key}'
            # Demand in dollars = demand units × unit price
            demand_dollars = (df_risk[demand_col] * df_risk['Unit_Price']).sum()
            demand_by_month.append(demand_dollars)

        # Total Supply across all at-risk parts (flat — snapshot)
        supply_total = (df_risk['On_Hand_Qty'] + df_risk['On_Order_Qty']) * df_risk['Unit_Price']
        supply_value = supply_total.sum()
        supply_by_month = [supply_value] * 36  # flat line

        # Build Plotly figure
        fig = go.Figure()

        # Demand line
        fig.add_trace(go.Scatter(
            x=months, y=demand_by_month,
            mode='lines+markers',
            name='Total Demand $',
            line=dict(color='#333333', width=2)
        ))

        # Supply line (flat)
        fig.add_trace(go.Scatter(
            x=months, y=supply_by_month,
            mode='lines',
            name='Total Supply $',
            line=dict(color='#2196F3', width=2, dash='dash')
        ))

        # Color the gap: red where demand > supply, yellow where supply > demand
        for i in range(len(months)):
            d = demand_by_month[i]
            s = supply_by_month[i]
            color = 'rgba(255, 80, 80, 0.25)' if d > s else 'rgba(255, 193, 7, 0.25)'
            fig.add_vrect(
                x0=months[i], x1=months[min(i+1, len(months)-1)],
                fillcolor=color, opacity=1, layer='below', line_width=0
            )

        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Dollar Value",
            yaxis_tickformat="$,.0f",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            plot_bgcolor='white',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

        # --- BREAKDOWN TABLE ---
        st.markdown("---")
        st.subheader("At-Risk Parts Breakdown")

        # Filters
        f1, f2, f3 = st.columns(3)

        with f1:
            action_filter = st.selectbox(
                "Filter by Action",
                options=["All", "Decision to Buy", "Risk of E&O"]
            )

        with f2:
            mfr_options = ["All"] + sorted(df_risk['Manufacturer_Name'].unique().tolist())
            mfr_filter = st.selectbox("Filter by Manufacturer", options=mfr_options)

        with f3:
            search_term = st.text_input("Search Part # or Description", placeholder="e.g. CAP or SH-10001")

        # Apply filters to df_risk before building df_table
        df_filtered = df_risk.copy()

        if action_filter != "All":
            df_filtered = df_filtered[df_filtered['Action'] == action_filter]

        if mfr_filter != "All":
            df_filtered = df_filtered[df_filtered['Manufacturer_Name'] == mfr_filter]

        if search_term:
            mask = (
                df_filtered['Part_Number'].str.contains(search_term, case=False, na=False) |
                df_filtered['Part_Description'].str.contains(search_term, case=False, na=False)
            )
            df_filtered = df_filtered[mask]

        st.caption(f"Showing {len(df_filtered)} of {len(df_risk)} at-risk parts")

        # Prepare display dataframe
        df_table = df_filtered[['Part_Number', 'Part_Description', 'Manufacturer_Name', 'Total_Gap_$', 'Action']].copy()

        # Sort by absolute gap descending (largest risk first)
        df_table = df_table.reindex(df_table['Total_Gap_$'].abs().sort_values(ascending=False).index)

        # Show Total_Gap_$ as positive with dollar formatting
        df_table['Gap ($)'] = df_table['Total_Gap_$'].abs().apply(lambda x: f"${x:,.0f}")
        df_table = df_table.drop(columns=['Total_Gap_$'])
        df_table = df_table.rename(columns={
            'Part_Number': 'Part #',
            'Part_Description': 'Description',
            'Manufacturer_Name': 'Manufacturer',
            'Action': 'Action Required'
        })

        # Apply row color styling
        def color_rows(row):
            if row['Action Required'] == 'Decision to Buy':
                return ['background-color: #FFD6D6'] * len(row)
            elif row['Action Required'] == 'Risk of E&O':
                return ['background-color: #FFF3CD'] * len(row)
            else:
                return [''] * len(row)

        styled = df_table.style.apply(color_rows, axis=1)
        st.dataframe(styled, use_container_width=True, hide_index=True)
