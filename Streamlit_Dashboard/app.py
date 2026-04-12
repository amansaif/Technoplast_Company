# ============================================================
#   VINAYAK TECHNOPLAST — STREAMLIT DASHBOARD
#   Data: April 2025 – February 2026
#   Features:
#   → Full year data support (April 2025 – Feb 2026)
#   → All charts clickable
#   → Customer click → shows that customer's products
#   → Indian format (₹ Cr / ₹ L)
#   → Working sidebar filters with search
#   Run: streamlit run app.py
# ============================================================

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Vinayak Technoplast Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
    /* ── Force Light Mode on ALL devices / browsers ── */
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stApp"],
    [data-testid="stMain"],
    [data-testid="block-container"],
    .main {
        background-color: #f4f6f9 !important;
        color: #1a1a2e !important;
    }
    /* Sidebar dark blue background */
    [data-testid="stSidebar"],
    [data-testid="stSidebarContent"] {
        background-color: #1B3A6B !important;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div {
        color: white !important;
    }
    /* Sidebar toggle arrow — always visible & styled */
    [data-testid="collapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        background-color: #1B3A6B !important;
        border-radius: 0 8px 8px 0 !important;
        top: 50% !important;
    }
    [data-testid="collapsedControl"] svg {
        fill: white !important;
    }
    .dashboard-header {
        background: linear-gradient(90deg, #1B3A6B, #2563a8);
        color: white; padding: 18px 24px;
        border-radius: 10px; margin-bottom: 16px;
    }
    .dashboard-header h1 { font-size: 20px; font-weight: 700; margin: 0; color: white; }
    .dashboard-header p  { font-size: 12px; margin: 3px 0 0; opacity: 0.8; color: white; }
    .kpi-card {
        background: white; border-radius: 10px;
        padding: 18px 20px; border-left: 5px solid;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    }
    .kpi-label { font-size: 11px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 5px; }
    .kpi-value { font-size: 26px; font-weight: 700; color: #1a1a2e; line-height: 1; }
    .kpi-sub   { font-size: 11px; color: #9ca3af; margin-top: 3px; }
    .section-title {
        font-size: 13px; font-weight: 700; color: #1B3A6B;
        text-transform: uppercase; letter-spacing: 0.5px;
        margin-bottom: 6px; padding-bottom: 5px;
        border-bottom: 2px solid #1B3A6B;
    }
    .click-hint { font-size: 10px; color: #9ca3af; margin-top: -4px; margin-bottom: 4px; }
    .filter-banner {
        background: #EFF6FF; border-left: 4px solid #1B3A6B;
        padding: 8px 14px; border-radius: 0 6px 6px 0;
        font-size: 12px; color: #1B3A6B; margin-bottom: 10px;
    }
    .product-panel {
        background: white; border-radius: 10px;
        border: 2px solid #1B3A6B;
        padding: 16px; margin-top: 10px;
        box-shadow: 0 4px 12px rgba(27,58,107,0.12);
    }
    .product-panel-title {
        font-size: 13px; font-weight: 700; color: #1B3A6B;
        margin-bottom: 10px; padding-bottom: 6px;
        border-bottom: 2px solid #1B3A6B;
    }
    #MainMenu {visibility: hidden;}
    footer    {visibility: hidden;}
    header    {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
#  LOAD DATA
# ─────────────────────────────────────────
@st.cache_data
def load_data():
    # os.path.dirname(__file__) — script ke saath wali directory use karo
    # Ye Streamlit Cloud AND local dono par kaam karta hai
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path  = os.path.join(base_dir, "portfolio_data.csv")
    df = pd.read_csv(csv_path, parse_dates=["Date"])

    # CSV ke anonymised column names → dashboard ke expected names
    df.rename(columns={
        "CustomerMapping.CustomerMapping": "Particulars",
        "ProductMapping.Custom":           "ItemDetails",
    }, inplace=True)

    # VchBillNo CSV mein nahi hai — Date + Customer se synthetic key banate hain
    df["VchBillNo"] = (
        df["Date"].dt.strftime("%Y%m%d") + "_" + df["Particulars"].astype(str)
    )

    str_cols = ["VchBillNo", "Particulars", "ItemDetails",
                "Unit", "MonthName", "DayName", "Category"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
    return df

df = load_data()

# Date info for header
date_min    = df["Date"].min().strftime("%b %Y")
date_max    = df["Date"].max().strftime("%b %Y")
data_period = f"{date_min} – {date_max}"


# ─────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────
for key in ["sel_customer", "sel_product", "sel_category", "sel_unit", "sel_day"]:
    if key not in st.session_state:
        st.session_state[key] = None


# ─────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Filters")
    st.markdown("---")

    st.markdown("**Category**")
    all_cats = sorted(df["Category"].dropna().unique().tolist())
    sel_cats = st.multiselect("", all_cats, default=all_cats,
                               label_visibility="collapsed", key="f_cat")

    st.markdown("---")
    st.markdown("**Year**")
    all_years = sorted(df["Year"].dropna().unique().tolist())
    sel_years = st.multiselect("", [str(y) for y in all_years],
                                default=[str(y) for y in all_years],
                                label_visibility="collapsed", key="f_year")

    st.markdown("---")
    st.markdown("**Month**")
    month_order = ["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"]
    all_months  = [m for m in month_order if m in df["MonthName"].unique().tolist()]
    sel_months  = st.multiselect("", all_months, default=all_months,
                                  label_visibility="collapsed", key="f_month")

    st.markdown("---")
    st.markdown("**Customer** *(type to search)*")
    all_customers = sorted(df["Particulars"].dropna().unique().tolist())
    sel_customers = st.multiselect("", all_customers, default=[],
                                    placeholder="Search customer...",
                                    label_visibility="collapsed", key="f_cust")

    st.markdown("---")
    st.markdown("**Unit**")
    all_units = sorted(df["Unit"].dropna().unique().tolist())
    sel_units = st.multiselect("", all_units, default=all_units,
                                label_visibility="collapsed", key="f_unit")

    st.markdown("---")
    if st.button("🔄 Reset All Filters", use_container_width=True):
        for key in ["sel_customer", "sel_product", "sel_category", "sel_unit", "sel_day"]:
            st.session_state[key] = None
        st.rerun()

    st.markdown(f"""
    <div style='font-size:10px;opacity:0.6;text-align:center;margin-top:12px;color:white;line-height:1.8;'>
    Data: {data_period}<br>
    Minor Project-II · BCA AI & DS<br>
    K.R. Mangalam University<br>Team Techmorph
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────
#  APPLY SIDEBAR FILTERS
# ─────────────────────────────────────────
fdf = df.copy()
if sel_cats:      fdf = fdf[fdf["Category"].isin(sel_cats)]
if sel_years:     fdf = fdf[fdf["Year"].astype(str).isin(sel_years)]
if sel_months:    fdf = fdf[fdf["MonthName"].isin(sel_months)]
if sel_customers: fdf = fdf[fdf["Particulars"].isin(sel_customers)]
if sel_units:     fdf = fdf[fdf["Unit"].isin(sel_units)]

# Apply click filters
cdf = fdf.copy()
if st.session_state.sel_customer: cdf = cdf[cdf["Particulars"] == st.session_state.sel_customer]
if st.session_state.sel_product:  cdf = cdf[cdf["ItemDetails"] == st.session_state.sel_product]
if st.session_state.sel_category: cdf = cdf[cdf["Category"]    == st.session_state.sel_category]
if st.session_state.sel_unit:     cdf = cdf[cdf["Unit"]         == st.session_state.sel_unit]
if st.session_state.sel_day:      cdf = cdf[cdf["DayName"]      == st.session_state.sel_day]


# ─────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────
def to_cr(v):   return f"₹ {v/10000000:.2f} Cr"
def to_lakh(v): return f"₹ {v/100000:.2f} L"

BLUE  = "#1B3A6B"
RED   = "#e74c3c"
GREEN = "#16a34a"
AMBER = "#d97706"
LBLUE = "#60a5fa"


# ─────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────
st.markdown(f"""
<div class="dashboard-header">
    <h1>📊 Sales Performance & Distribution Dashboard</h1>
    <p>Vinayak Technoplast Pvt. Ltd. · Nangloi, New Delhi &nbsp;|&nbsp; Data: {data_period}</p>
</div>""", unsafe_allow_html=True)

# Active filter banner
active = []
if st.session_state.sel_customer: active.append(f"Customer: <b>{st.session_state.sel_customer}</b>")
if st.session_state.sel_product:  active.append(f"Product: <b>{st.session_state.sel_product}</b>")
if st.session_state.sel_category: active.append(f"Category: <b>{st.session_state.sel_category}</b>")
if st.session_state.sel_unit:     active.append(f"Unit: <b>{st.session_state.sel_unit}</b>")
if st.session_state.sel_day:      active.append(f"Day: <b>{st.session_state.sel_day}</b>")
if active:
    st.markdown(f"""
    <div class="filter-banner">
        🔍 Active Filter — {" · ".join(active)}
        &nbsp;&nbsp;<span style='opacity:0.6;font-size:10px;'>(Click same item again to deselect · or use Reset button)</span>
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────
#  KPI CARDS
# ─────────────────────────────────────────
total_rev  = cdf["Amount"].sum()
total_cust = cdf["Particulars"].nunique()
total_ord  = cdf["VchBillNo"].nunique()
order_vals = cdf.groupby("VchBillNo")["Amount"].sum()
avg_ord    = order_vals.mean() if len(order_vals) > 0 else 0

c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, "#1B3A6B", "Total Revenue",   to_cr(total_rev),   "Full period"),
    (c2, "#16a34a", "Total Customers", str(total_cust),    "Unique buyers"),
    (c3, "#d97706", "Total Orders",    f"{total_ord:,}",   "Unique vouchers"),
    (c4, "#dc2626", "Avg Order Value", to_lakh(avg_ord),   "Per voucher"),
]
for col, color, label, value, sub in cards:
    with col:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color:{color};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ─────────────────────────────────────────
#  ROW 2 — Top Customers + Right Column
# ─────────────────────────────────────────
col_l, col_r = st.columns([3, 2])

with col_l:
    st.markdown('<div class="section-title">Top 10 Customers by Revenue</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="click-hint">👆 Click a bar — see that customer\'s products below the chart</div>',
                unsafe_allow_html=True)

    top_cust = (fdf.groupby("Particulars")["Amount"]
                .sum().sort_values(ascending=False).head(10).reset_index())
    top_cust.columns = ["Customer", "Revenue"]
    top_cust["Revenue_Cr"] = (top_cust["Revenue"] / 10000000).round(2)
    top_cust["Label"]      = top_cust["Revenue_Cr"].apply(lambda x: f"₹{x:.2f} Cr")
    top_cust["Color"]      = top_cust["Customer"].apply(
        lambda x: RED if x == st.session_state.sel_customer else BLUE)

    fig_cust = go.Figure(go.Bar(
        x=top_cust["Revenue_Cr"], y=top_cust["Customer"],
        orientation="h", text=top_cust["Label"], textposition="outside",
        marker_color=top_cust["Color"].tolist(),
        hovertemplate="<b>%{y}</b><br>Revenue: %{text}<extra></extra>"
    ))
    fig_cust.update_layout(
        height=370, margin=dict(l=0, r=120, t=10, b=10),
        xaxis_title="Revenue (₹ Cr)", yaxis_title="",
        yaxis=dict(categoryorder="total ascending"),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(size=11), clickmode="event+select"
    )
    fig_cust.update_xaxes(showgrid=True, gridcolor="#f0f0f0")

    ev_cust = st.plotly_chart(fig_cust, use_container_width=True,
                               on_select="rerun", key="chart_cust")
    if ev_cust and ev_cust.get("selection", {}).get("points"):
        clicked = ev_cust["selection"]["points"][0].get("y")
        if clicked:
            if st.session_state.sel_customer == clicked:
                st.session_state.sel_customer = None
            else:
                st.session_state.sel_customer = clicked
                st.session_state.sel_product  = None
            st.rerun()

    # ── CUSTOMER PRODUCTS PANEL ──────────────────────────────
    if st.session_state.sel_customer:
        cust_name = st.session_state.sel_customer

        cust_prod_df = (
            fdf[fdf["Particulars"] == cust_name]
            .groupby("ItemDetails")
            .agg(
                Revenue  = ("Amount",    "sum"),
                Qty      = ("Qty",       "sum"),
                Orders   = ("VchBillNo", "nunique"),
                AvgPrice = ("Price",     "mean")
            )
            .sort_values("Revenue", ascending=False)
            .reset_index()
        )
        cust_prod_df["Revenue_L"] = (cust_prod_df["Revenue"] / 100000).round(2)
        cust_prod_df["AvgPrice"]  = cust_prod_df["AvgPrice"].round(2)
        cust_prod_df["Rev_Label"] = cust_prod_df["Revenue_L"].apply(lambda x: f"₹{x:.2f}L")

        total_cust_rev = cust_prod_df["Revenue"].sum()
        n_products     = len(cust_prod_df)
        n_orders_cust  = fdf[fdf["Particulars"] == cust_name]["VchBillNo"].nunique()

        st.markdown(f"""
        <div class="product-panel">
            <div class="product-panel-title">
                📦 Products purchased by — {cust_name}
            </div>
            <div style='display:flex;gap:20px;margin-bottom:12px;flex-wrap:wrap;'>
                <div style='font-size:11px;color:#6b7280;'>
                    Total Revenue: <b style='color:#1B3A6B;'>{to_cr(total_cust_rev)}</b>
                </div>
                <div style='font-size:11px;color:#6b7280;'>
                    Products: <b style='color:#1B3A6B;'>{n_products}</b>
                </div>
                <div style='font-size:11px;color:#6b7280;'>
                    Total Orders: <b style='color:#1B3A6B;'>{n_orders_cust}</b>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

        top_cust_prods = cust_prod_df.head(10)
        fig_cp = go.Figure(go.Bar(
            x=top_cust_prods["Revenue_L"],
            y=top_cust_prods["ItemDetails"],
            orientation="h",
            text=top_cust_prods["Rev_Label"],
            textposition="outside",
            marker_color=GREEN,
            customdata=top_cust_prods[["Qty", "Orders", "AvgPrice"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: %{text}<br>"
                "Qty Sold: %{customdata[0]:,.0f}<br>"
                "Orders: %{customdata[1]}<br>"
                "Avg Price: ₹%{customdata[2]:.2f}<extra></extra>"
            )
        ))
        fig_cp.update_layout(
            height=min(80 + len(top_cust_prods) * 36, 400),
            margin=dict(l=0, r=100, t=8, b=8),
            xaxis_title="Revenue (₹ Lakhs)", yaxis_title="",
            yaxis=dict(categoryorder="total ascending"),
            plot_bgcolor="white", paper_bgcolor="white", font=dict(size=10)
        )
        fig_cp.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
        st.plotly_chart(fig_cp, use_container_width=True, key="chart_cust_prod")

        with st.expander(f"📋 Full product list — {cust_name} ({n_products} products)"):
            display_df = cust_prod_df[
                ["ItemDetails", "Revenue_L", "Qty", "Orders", "AvgPrice"]
            ].copy()
            display_df.columns = ["Product", "Revenue (₹L)", "Total Qty", "Orders", "Avg Price (₹)"]
            display_df["Revenue (₹L)"]  = display_df["Revenue (₹L)"].apply(lambda x: f"₹{x:.2f}L")
            display_df["Avg Price (₹)"] = display_df["Avg Price (₹)"].apply(lambda x: f"₹{x:.2f}")
            display_df["Total Qty"]     = display_df["Total Qty"].apply(lambda x: f"{x:,.0f}")
            st.dataframe(display_df, use_container_width=True, hide_index=True)


with col_r:
    st.markdown('<div class="section-title">Revenue by Category</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="click-hint">👆 Click a slice to filter</div>',
                unsafe_allow_html=True)

    cat_df = cdf.groupby("Category")["Amount"].sum().reset_index()
    cat_df.columns = ["Category", "Revenue"]
    cat_df["Revenue_Cr"] = (cat_df["Revenue"] / 10000000).round(2)
    cat_df["Color"] = cat_df["Category"].apply(
        lambda x: RED if x == st.session_state.sel_category
        else (BLUE if x == "Raw Material" else LBLUE))

    fig_donut = go.Figure(go.Pie(
        labels=cat_df["Category"], values=cat_df["Revenue_Cr"],
        hole=0.55, marker_colors=cat_df["Color"].tolist(),
        textinfo="label+percent", textfont_size=12,
        hovertemplate="<b>%{label}</b><br>₹%{value:.2f} Cr · %{percent}<extra></extra>"
    ))
    fig_donut.update_layout(
        height=215, margin=dict(l=0, r=0, t=5, b=0),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.28),
        paper_bgcolor="white", clickmode="event+select"
    )
    ev_donut = st.plotly_chart(fig_donut, use_container_width=True,
                                on_select="rerun", key="chart_donut")
    if ev_donut and ev_donut.get("selection", {}).get("points"):
        pts = ev_donut["selection"]["points"]
        if pts:
            clicked = pts[0].get("label")
            if clicked:
                st.session_state.sel_category = (
                    None if st.session_state.sel_category == clicked else clicked)
                st.rerun()

    st.markdown('<div class="section-title">Unit-wise Revenue</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="click-hint">👆 Click a bar to filter</div>',
                unsafe_allow_html=True)

    unit_df = (cdf.groupby("Unit")["Amount"]
               .sum().sort_values(ascending=True).reset_index())
    unit_df.columns = ["Unit", "Revenue"]
    unit_df["Revenue_Cr"] = (unit_df["Revenue"] / 10000000).round(2)
    unit_df["Color"] = unit_df["Unit"].apply(
        lambda x: RED if x == st.session_state.sel_unit else BLUE)

    fig_unit = go.Figure(go.Bar(
        x=unit_df["Revenue_Cr"], y=unit_df["Unit"], orientation="h",
        text=unit_df["Revenue_Cr"].apply(lambda x: f"₹{x:.2f}Cr"),
        textposition="outside", marker_color=unit_df["Color"].tolist(),
        hovertemplate="<b>%{y}</b><br>Revenue: %{text}<extra></extra>"
    ))
    fig_unit.update_layout(
        height=205, margin=dict(l=0, r=90, t=5, b=10),
        xaxis_title="Revenue (₹ Cr)", yaxis_title="",
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(size=11), clickmode="event+select"
    )
    fig_unit.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    ev_unit = st.plotly_chart(fig_unit, use_container_width=True,
                               on_select="rerun", key="chart_unit")
    if ev_unit and ev_unit.get("selection", {}).get("points"):
        pts = ev_unit["selection"]["points"]
        if pts:
            clicked = pts[0].get("y")
            if clicked:
                st.session_state.sel_unit = (
                    None if st.session_state.sel_unit == clicked else clicked)
                st.rerun()


# ─────────────────────────────────────────
#  ROW 3 — Monthly Trend (full width)
# ─────────────────────────────────────────
st.markdown('<div class="section-title">Total Revenue by Month</div>',
            unsafe_allow_html=True)

monthly = (cdf.groupby(["Year", "Month", "MonthName"])["Amount"]
           .sum().reset_index().sort_values(["Year", "Month"]))
monthly["MonthYear"] = monthly["MonthName"] + " " + monthly["Year"].astype(str)
monthly["Revenue_L"] = (monthly["Amount"] / 100000).round(2)

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=monthly["MonthYear"], y=monthly["Revenue_L"],
    mode="lines+markers+text",
    line=dict(color=BLUE, width=2.5),
    marker=dict(size=8, color=BLUE),
    text=monthly["Revenue_L"].apply(lambda x: f"₹{x:.0f}L"),
    textposition="top center", textfont=dict(size=9),
    hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:.2f}L<extra></extra>"
))
fig_trend.update_layout(
    height=270, margin=dict(l=0, r=0, t=20, b=10),
    xaxis_title="Month", yaxis_title="Revenue (₹ Lakhs)",
    plot_bgcolor="white", paper_bgcolor="white", font=dict(size=11)
)
fig_trend.update_xaxes(showgrid=False)
fig_trend.update_yaxes(showgrid=True, gridcolor="#f0f0f0")
st.plotly_chart(fig_trend, use_container_width=True, key="chart_trend")


# ─────────────────────────────────────────
#  ROW 4 — Top Products + Day of Week
# ─────────────────────────────────────────
col_p, col_d = st.columns([3, 2])

with col_p:
    st.markdown('<div class="section-title">Top 10 Products by Revenue</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="click-hint">👆 Click a bar to filter dashboard</div>',
                unsafe_allow_html=True)

    top_prod = (fdf.groupby("ItemDetails")["Amount"]
                .sum().sort_values(ascending=False).head(10).reset_index())
    top_prod.columns = ["Product", "Revenue"]
    top_prod["Revenue_L"] = (top_prod["Revenue"] / 100000).round(1)
    top_prod["Label"]     = top_prod["Revenue_L"].apply(lambda x: f"₹{x:.1f}L")
    top_prod["Color"]     = top_prod["Product"].apply(
        lambda x: RED if x == st.session_state.sel_product else GREEN)

    fig_prod = go.Figure(go.Bar(
        x=top_prod["Revenue_L"], y=top_prod["Product"],
        orientation="h", text=top_prod["Label"], textposition="outside",
        marker_color=top_prod["Color"].tolist(),
        hovertemplate="<b>%{y}</b><br>Revenue: %{text}<extra></extra>"
    ))
    fig_prod.update_layout(
        height=340, margin=dict(l=0, r=80, t=10, b=10),
        xaxis_title="Revenue (₹ Lakhs)", yaxis_title="",
        yaxis=dict(categoryorder="total ascending"),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(size=11), clickmode="event+select"
    )
    fig_prod.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    ev_prod = st.plotly_chart(fig_prod, use_container_width=True,
                               on_select="rerun", key="chart_prod")
    if ev_prod and ev_prod.get("selection", {}).get("points"):
        clicked = ev_prod["selection"]["points"][0].get("y")
        if clicked:
            if st.session_state.sel_product == clicked:
                st.session_state.sel_product  = None
            else:
                st.session_state.sel_product  = clicked
                st.session_state.sel_customer = None
            st.rerun()

with col_d:
    st.markdown('<div class="section-title">Avg Revenue by Day of Week</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="click-hint">👆 Click a bar to filter dashboard</div>',
                unsafe_allow_html=True)

    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    day_avg = (cdf.groupby("DayName")["Amount"]
               .mean().reindex(day_order).dropna().reset_index())
    day_avg.columns = ["Day", "Avg_Revenue"]
    day_avg["Revenue_L"] = (day_avg["Avg_Revenue"] / 100000).round(2)
    day_avg["Color"]     = day_avg["Day"].apply(
        lambda x: RED if x == st.session_state.sel_day else AMBER)

    fig_day = go.Figure(go.Bar(
        x=day_avg["Day"], y=day_avg["Revenue_L"],
        marker_color=day_avg["Color"].tolist(),
        text=day_avg["Revenue_L"].apply(lambda x: f"₹{x:.1f}L"),
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Avg Revenue: ₹%{y:.2f}L<extra></extra>"
    ))
    fig_day.update_layout(
        height=340, margin=dict(l=0, r=0, t=20, b=10),
        xaxis_title="", yaxis_title="Avg Revenue (₹ L)",
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(size=10), clickmode="event+select"
    )
    fig_day.update_xaxes(showgrid=False, tickangle=-30)
    fig_day.update_yaxes(showgrid=True, gridcolor="#f0f0f0")
    ev_day = st.plotly_chart(fig_day, use_container_width=True,
                              on_select="rerun", key="chart_day")
    if ev_day and ev_day.get("selection", {}).get("points"):
        clicked = ev_day["selection"]["points"][0].get("x")
        if clicked:
            st.session_state.sel_day = (
                None if st.session_state.sel_day == clicked else clicked)
            st.rerun()


# ─────────────────────────────────────────
#  INSIGHTS
# ─────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="section-title">Key Business Insights</div>',
            unsafe_allow_html=True)

rev_all    = fdf["Amount"].sum()
top2_rev   = fdf.groupby("Particulars")["Amount"].sum().nlargest(2).sum()
top2_pct   = (top2_rev / rev_all * 100) if rev_all > 0 else 0
raw_rev    = fdf[fdf["Category"] == "Raw Material"]["Amount"].sum()
raw_pct    = (raw_rev / rev_all * 100) if rev_all > 0 else 0
top_cname  = fdf.groupby("Particulars")["Amount"].sum().idxmax() if len(fdf) > 0 else "N/A"
top_pname  = fdf.groupby("ItemDetails")["Amount"].sum().idxmax()  if len(fdf) > 0 else "N/A"
peak_month = (fdf.groupby(["Year", "Month", "MonthName"])["Amount"].sum()
              .reset_index().sort_values("Amount", ascending=False)
              .iloc[0] if len(fdf) > 0 else None)

i1, i2, i3, i4 = st.columns(4)
with i1: st.metric("Revenue Concentration", f"{top2_pct:.1f}%",
                    delta="Top 2 customers ⚠️", delta_color="inverse")
with i2: st.metric("Raw Material Share", f"{raw_pct:.1f}%",
                    delta="of total revenue")
with i3: st.metric("Top Customer",
                    top_cname.split()[0] + "..." if len(top_cname) > 14 else top_cname)
with i4:
    if peak_month is not None:
        st.metric("Peak Month",
                  f"{peak_month['MonthName']} {int(peak_month['Year'])}",
                  delta=f"₹{peak_month['Amount']/10000000:.2f} Cr")
    else:
        st.metric("Peak Month", "N/A")


# ─────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────
st.markdown(f"""
<div style='
    background:linear-gradient(90deg,#1B3A6B,#2563a8);
    border-radius:10px; padding:20px 28px; margin-top:16px;
'>
    <div style='display:flex;justify-content:space-between;
    align-items:flex-start;flex-wrap:wrap;gap:12px;'>
        <div>
            <div style='font-size:15px;font-weight:700;color:white;margin-bottom:4px;'>
                Vinayak Technoplast Pvt. Ltd.
            </div>
            <div style='font-size:12px;color:rgba(255,255,255,0.75);line-height:1.8;'>
                F6, DSIIDC Industrial Complex, Rohtak Road<br>
                Nangloi, New Delhi · 110041<br>
                Data Period: {data_period}
            </div>
        </div>
        <div style='text-align:right;'>
            <div style='font-size:13px;font-weight:600;color:white;margin-bottom:4px;'>
                Team Techmorph
            </div>
            <div style='font-size:11px;color:rgba(255,255,255,0.75);line-height:1.8;'>
                Minor Project-II · BCA AI & Data Science<br>
                K.R. Mangalam University, Gurugram<br>
                Semester 4 · 2025–26
            </div>
        </div>
    </div>
    <div style='border-top:1px solid rgba(255,255,255,0.2);
    padding-top:10px;margin-top:14px;font-size:10px;
    color:rgba(255,255,255,0.5);text-align:center;'>
        Sales Performance & Distribution Analysis &nbsp;·&nbsp;
        Built with Python, Pandas & Streamlit
    </div>
</div>
""", unsafe_allow_html=True)
