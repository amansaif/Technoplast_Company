# ============================================================
#   PHASE 6 — FINAL BUSINESS INSIGHTS & SUMMARY REPORT
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   IS FILE MEIN KYA HOGA:
#   → Saare phases ke results ek jagah
#   → 7 business insights (PPT ke liye ready)
#   → Executive summary print hogi
#   → Ek final summary dashboard chart
#
#   DEPENDENCY: Pehle phase1 se phase5 chalao!
#   RUN: python phase6_insights.py
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.gridspec as gridspec
import seaborn as sns
import os

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'DejaVu Sans'

print("=" * 60)
print("  PHASE 6 — FINAL BUSINESS INSIGHTS")
print("=" * 60)

df = pd.read_csv("output/clean_data.csv", parse_dates=['Date'])
print(f"\n  ✅ Data loaded → {len(df)} rows")


# ─────────────────────────────────────────
#  ALL CALCULATIONS (baaki phases se)
# ─────────────────────────────────────────

total_rev    = df['Amount'].sum()
n_vouchers   = df['VchBillNo'].nunique()
n_customers  = df['Particulars'].nunique()
n_products   = df['ItemDetails'].nunique()

# Customer data
cust = df.groupby('Particulars').agg(
    Revenue   = ('Amount', 'sum'),
    Orders    = ('VchBillNo', 'nunique')
).sort_values('Revenue', ascending=False)
top2_pct = cust.head(2)['Revenue'].sum() / total_rev * 100
top_cust = cust.index[0]

# Product data
prod = df.groupby('ItemDetails')['Amount'].sum().sort_values(ascending=False)
top_prod = prod.index[0]

# Category data
cat_rev  = df.groupby('Category')['Amount'].sum()
raw_pct  = cat_rev.get('Raw Material', 0) / total_rev * 100
part_pct = cat_rev.get('Auto Parts', 0)   / total_rev * 100

# Time data
daily = df.groupby('Date')['Amount'].sum().reset_index()
peak_day = daily.loc[daily['Amount'].idxmax()]
avg_daily = daily['Amount'].mean()

day_order = ['Monday','Tuesday','Wednesday',
             'Thursday','Friday','Saturday','Sunday']
best_day = (df.groupby('DayName')['Amount']
              .mean()
              .reindex(day_order)
              .dropna()
              .idxmax())


# ─────────────────────────────────────────
#  7 BUSINESS INSIGHTS
# ─────────────────────────────────────────
#
#  Yeh section mentor presentation ke liye hai.
#  Technical terms nahi — plain business language.

print("\n" + "=" * 60)
print("  7 KEY BUSINESS INSIGHTS")
print("=" * 60)

insights = [
    {
        "no"     : 1,
        "title"  : "Revenue Concentration Risk",
        "finding": f"Top 2 customers contribute {top2_pct:.1f}% of total revenue.",
        "impact" : "High dependency — if one customer leaves, revenue drops significantly.",
        "action" : "Diversify customer base. Target 10+ new customers next quarter."
    },
    {
        "no"     : 2,
        "title"  : "Two Business Models in One Company",
        "finding": f"Raw Material = {raw_pct:.1f}% revenue | Auto Parts = {part_pct:.1f}% revenue.",
        "impact" : "Both streams need separate strategies — different pricing, margins, customers.",
        "action" : "Analyze profitability of each stream separately for better decision-making."
    },
    {
        "no"     : 3,
        "title"  : "Most Loyal Customer",
        "finding": f"JSG Innotech placed {cust.loc[cust.index.str.contains('JSG', na=False), 'Orders'].max()} orders in one month — highest frequency.",
        "impact" : "Strong relationship. Any service disruption can cause multiple order cancellations.",
        "action" : "Prioritize JSG Innotech for on-time delivery. Offer volume discounts."
    },
    {
        "no"     : 4,
        "title"  : "Top Revenue Product",
        "finding": f"{top_prod} is the highest revenue product.",
        "impact" : "This product is critical to overall revenue performance.",
        "action" : "Ensure consistent stock and competitive pricing for this product."
    },
    {
        "no"     : 5,
        "title"  : "Peak Sales Day Pattern",
        "finding": f"Peak day was {peak_day['Date'].date()} with ₹{peak_day['Amount']/1e5:.1f}L revenue.",
        "impact" : f"Best day of week overall: {best_day}.",
        "action" : "Schedule deliveries and staffing around peak days for efficiency."
    },
    {
        "no"     : 6,
        "title"  : "Price Inconsistency",
        "finding": "Same products are sold at different prices to different customers.",
        "impact" : "Customers may negotiate aggressively if they discover pricing differences.",
        "action" : "Create a formal price list. Allow structured discounts based on volume tiers."
    },
    {
        "no"     : 7,
        "title"  : "1-Month vs Full Year Limitation",
        "finding": "Current analysis is based on April 2025 only — 1 month of data.",
        "impact" : "No seasonal trends, YoY growth, or quarterly patterns visible yet.",
        "action" : "Collect full year data. Monthly trends will reveal seasonal demand peaks."
    }
]

for ins in insights:
    print(f"""
  ┌─ Insight {ins['no']}: {ins['title']} {'─'*(40-len(ins['title']))}
  │  Finding : {ins['finding']}
  │  Impact  : {ins['impact']}
  │  Action  : {ins['action']}
  └{'─'*58}""")


# ─────────────────────────────────────────
#  FINAL SUMMARY DASHBOARD (1 chart)
# ─────────────────────────────────────────
#
#  gridspec → matplotlib ka advanced layout tool
#  Isse ek figure mein multiple charts alag sizes ke
#  rakh sakte hain. Regular subplots mein sab equal size hote.
#
#  GridSpec(rows, cols) → grid define karo
#  fig.add_subplot(gs[row_start:row_end, col_start:col_end])
#  → kaunse grid cells ko use karna hai

print("\n" + "-" * 60)
print("  FINAL DASHBOARD CHART")
print("-" * 60)

fig = plt.figure(figsize=(16, 10))
fig.suptitle('Vinayak Technoplast — Sales Summary Dashboard\nApril 2025',
             fontsize=16, fontweight='bold', y=0.98)

gs = gridspec.GridSpec(2, 3, figure=fig,
                        hspace=0.45, wspace=0.35)

# ── Panel 1: Top 5 Customers (top-left, spans 2 cols) ───────
ax1 = fig.add_subplot(gs[0, :2])
top5 = cust.head(5).reset_index()
colors_c = ['#c0392b','#e67e22','#3498db','#2ecc71','#9b59b6']
bars = ax1.barh(top5['Particulars'][::-1],
                top5['Revenue'][::-1], color=colors_c)
ax1.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax1.set_title('Top 5 Customers', fontweight='bold')

# ── Panel 2: Category Pie (top-right) ───────────────────────
ax2 = fig.add_subplot(gs[0, 2])
ax2.pie(cat_rev, labels=cat_rev.index, autopct='%1.1f%%',
        colors=['#4C72B0','#DD8452'], startangle=90,
        textprops={'fontsize': 10})
ax2.set_title('Revenue by Category', fontweight='bold')

# ── Panel 3: Daily Trend (bottom-left, spans 2 cols) ────────
ax3 = fig.add_subplot(gs[1, :2])
ma7 = daily['Amount'].rolling(7, min_periods=1).mean()
ax3.bar(daily['Date'], daily['Amount'],
        color='steelblue', alpha=0.5, label='Daily', width=0.7)
ax3.plot(daily['Date'], ma7,
         color='crimson', linewidth=2, label='7-Day Avg')
ax3.xaxis.set_major_formatter(
    plt.matplotlib.dates.DateFormatter('%d %b'))
ax3.xaxis.set_major_locator(
    plt.matplotlib.dates.DayLocator(interval=5))
plt.setp(ax3.xaxis.get_majorticklabels(), rotation=30, ha='right')
ax3.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax3.set_title('Daily Revenue Trend', fontweight='bold')
ax3.legend(fontsize=8)

# ── Panel 4: Top 5 Products (bottom-right) ──────────────────
ax4 = fig.add_subplot(gs[1, 2])
top5_prod = prod.head(5).reset_index()
top5_prod.columns = ['Product', 'Revenue']
top5_prod['ShortName'] = top5_prod['Product'].str[:18]
bars4 = ax4.barh(top5_prod['ShortName'][::-1],
                 top5_prod['Revenue'][::-1],
                 color=sns.color_palette("rocket", 5))
ax4.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax4.set_title('Top 5 Products', fontweight='bold')

plt.savefig('charts/final_dashboard.png', dpi=150, bbox_inches='tight')
plt.show()
print("  ✅ Saved → charts/final_dashboard.png")


# ─────────────────────────────────────────
#  COMPLETE PROJECT SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 60)
print("  PROJECT COMPLETE — EXECUTIVE SUMMARY")
print("=" * 60)
print(f"""
  ┌─────────────────────────────────────────────────────┐
  │           VINAYAK TECHNOPLAST                       │
  │           Sales Analysis — April 2025               │
  ├─────────────────────────────────────────────────────┤
  │  Total Revenue   : ₹{total_rev:>14,.0f}              │
  │  Total Vouchers  : {n_vouchers:<6}                              │
  │  Customers       : {n_customers:<6}                              │
  │  Products        : {n_products:<6}                              │
  ├─────────────────────────────────────────────────────┤
  │  Top Customer    : {top_cust[:35]:<35}  │
  │  Top Product     : {top_prod[:35]:<35}  │
  │  Peak Day        : {str(peak_day['Date'].date()):<35}  │
  │  Best Weekday    : {best_day:<35}  │
  ├─────────────────────────────────────────────────────┤
  │  Raw Material    : {raw_pct:.1f}% of revenue                     │
  │  Auto Parts      : {part_pct:.1f}% of revenue                     │
  │  Top 2 Cust Rev  : {top2_pct:.1f}% ⚠️  (concentration risk)      │
  └─────────────────────────────────────────────────────┘

  All charts → charts/ folder
  Phase files run order:
    1. phase1_data_cleaning.py
    2. phase2_eda.py
    3. phase3_customer_analysis.py
    4. phase4_product_analysis.py
    5. phase5_time_analysis.py
    6. phase6_insights.py   ← (you are here)
""")
