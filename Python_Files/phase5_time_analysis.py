# ============================================================
#   PHASE 5 — TIME TREND ANALYSIS
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   IS FILE MEIN KYA HOGA:
#   → Daily revenue trend
#   → Weekly heatmap
#   → Monthly trends (1 year data aane pe)
#   → Quarterly breakdown
#   → Peak vs low days analysis
#
#   DEPENDENCY: Pehle phase1_data_cleaning.py chalao!
#   RUN: python phase5_time_analysis.py
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
import seaborn as sns
import os

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.family'] = 'DejaVu Sans'

print("=" * 55)
print("  PHASE 5 — TIME TREND ANALYSIS")
print("=" * 55)

df = pd.read_csv("output/clean_data.csv", parse_dates=['Date'])
months_available = df['Month'].nunique()
print(f"\n  ✅ Data loaded → {len(df)} rows")
print(f"  Months in dataset : {months_available}")
print(f"  Date range        : {df['Date'].min().date()} → {df['Date'].max().date()}")


# ─────────────────────────────────────────
#  STEP 1 — Daily Revenue
# ─────────────────────────────────────────
#
#  groupby('Date') → har din ke liye ek row
#  sum() → us din ke saare transactions ka total
#
#  Moving Average kya hota hai?
#  → Har din ka average nikaalo, last N days ko milake
#  → Spikes (outliers) smooth ho jaate hain
#  → Asli trend clearly dikhta hai
#
#  rolling(7) → 7-day window use karo
#  min_periods=1 → starting days mein bhi calculate karo
#  (pehle 7 days mein puri window nahi hogi)

print("\n" + "-" * 55)
print("  STEP 1: DAILY REVENUE CALCULATION")
print("-" * 55)

daily = df.groupby('Date')['Amount'].sum().reset_index()
daily.columns = ['Date', 'Revenue']

# Rolling averages
daily['MA3'] = daily['Revenue'].rolling(3, min_periods=1).mean()   # 3-day avg
daily['MA7'] = daily['Revenue'].rolling(7, min_periods=1).mean()   # 7-day avg

peak_day = daily.loc[daily['Revenue'].idxmax()]
low_day  = daily.loc[daily['Revenue'].idxmin()]

print(f"\n  Total days with sales : {len(daily)}")
print(f"  Peak day  : {peak_day['Date'].date()}  →  ₹{peak_day['Revenue']/1e5:.1f}L")
print(f"  Lowest day: {low_day['Date'].date()}   →  ₹{low_day['Revenue']/1e5:.1f}L")
print(f"  Avg daily revenue     : ₹{daily['Revenue'].mean()/1e5:.1f}L")


# ─────────────────────────────────────────
#  STEP 2 — Weekly Pattern
# ─────────────────────────────────────────
#
#  Har din of week ka average revenue nikalo.
#  Kaunsa din sabse productive hai?

print("\n" + "-" * 55)
print("  STEP 2: DAY-OF-WEEK PATTERN")
print("-" * 55)

day_order = ['Monday','Tuesday','Wednesday',
             'Thursday','Friday','Saturday','Sunday']
day_avg = (df.groupby('DayName')['Amount']
             .mean()
             .reindex(day_order)
             .dropna())

print("\n  Average Revenue by Day:")
for day, avg in day_avg.items():
    bar = '█' * int(avg / day_avg.max() * 20)
    print(f"  {day:<12} {bar:<20}  ₹{avg/1e5:.1f}L avg")


# ─────────────────────────────────────────
#  STEP 3 — Monthly & Quarterly (1 year data)
# ─────────────────────────────────────────

if months_available > 1:
    print("\n" + "-" * 55)
    print("  STEP 3: MONTHLY REVENUE")
    print("-" * 55)

    month_order = ['Jan','Feb','Mar','Apr','May','Jun',
                   'Jul','Aug','Sep','Oct','Nov','Dec']
    monthly = (df.groupby('MonthName')['Amount']
                 .sum()
                 .reindex(month_order)
                 .dropna()
                 .reset_index())
    monthly.columns = ['Month', 'Revenue']

    peak_month = monthly.loc[monthly['Revenue'].idxmax()]
    print(f"\n  Peak month  : {peak_month['Month']}  →  ₹{peak_month['Revenue']/1e5:.1f}L")
    print(f"  Annual total: ₹{monthly['Revenue'].sum()/1e7:.2f} Cr")

    # YoY growth check (agar 2 saal data hai)
    if df['Year'].nunique() > 1:
        yearly = df.groupby('Year')['Amount'].sum()
        print("\n  Year-over-Year Revenue:")
        for year, rev in yearly.items():
            print(f"    {year}: ₹{rev/1e7:.2f} Cr")

else:
    print("\n  ℹ️  Only 1 month found → Monthly/Quarterly charts will")
    print("     appear automatically when full year data is loaded.")


# ─────────────────────────────────────────
#  PLOT 1 — Daily Revenue Trend
# ─────────────────────────────────────────
#
#  Bar chart + Line chart combo:
#  → Bars = actual daily revenue
#  → Red line = 7-day moving average (smooth trend)
#  → Green dot = peak day mark

print("\n" + "-" * 55)
print("  PLOT 1: Daily Revenue Trend")
print("-" * 55)

fig, ax = plt.subplots(figsize=(14, 5))

# Daily bars
ax.bar(daily['Date'], daily['Revenue'],
       color='steelblue', alpha=0.5, label='Daily Revenue', width=0.7)

# 7-day moving average line
ax.plot(daily['Date'], daily['MA7'],
        color='crimson', linewidth=2.5, label='7-Day Moving Avg', zorder=3)

# Peak day highlight
ax.scatter(peak_day['Date'], peak_day['Revenue'],
           color='#e74c3c', zorder=5, s=100, label='Peak Day')
ax.annotate(
    f"Peak\n₹{peak_day['Revenue']/1e5:.1f}L",
    xy=(peak_day['Date'], peak_day['Revenue']),
    xytext=(10, 10), textcoords='offset points',
    fontsize=9, color='crimson',
    arrowprops=dict(arrowstyle='->', color='crimson', lw=1.2)
)

# Format X-axis dates
ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
ax.xaxis.set_major_locator(mdates.DayLocator(interval=3))
plt.xticks(rotation=45)

ax.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title('Daily Revenue Trend with 7-Day Moving Average',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Revenue (Lakhs)')
ax.legend()
plt.tight_layout()
plt.savefig('charts/time_01_daily_trend.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/time_01_daily_trend.png")


# ─────────────────────────────────────────
#  PLOT 2 — Weekly Heatmap
# ─────────────────────────────────────────
#
#  Heatmap rows = week number
#  Heatmap columns = day of week
#  Color = revenue for that day
#
#  Isse patterns dikhte hain:
#  → Kaunse weeks high sales ke the?
#  → Kaunse days consistently busy hain?

print("\n" + "-" * 55)
print("  PLOT 2: Weekly Heatmap")
print("-" * 55)

hmap_data = (df.groupby(['Week', 'DayName'])['Amount']
               .sum()
               .unstack(fill_value=0))

existing_days = [d for d in day_order if d in hmap_data.columns]
hmap_data = hmap_data[existing_days] / 1e5    # Lakhs mein

fig, ax = plt.subplots(figsize=(13, 4))
sns.heatmap(
    hmap_data,
    annot=True,
    fmt='.1f',
    cmap='YlOrRd',
    linewidths=0.5,
    ax=ax,
    cbar_kws={'label': 'Revenue (₹ Lakhs)'}
)
ax.set_title('Weekly Sales Heatmap  (Values in ₹ Lakhs)',
             fontsize=13, fontweight='bold')
ax.set_xlabel('Day of Week')
ax.set_ylabel('Week Number')
plt.tight_layout()
plt.savefig('charts/time_02_weekly_heatmap.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/time_02_weekly_heatmap.png")


# ─────────────────────────────────────────
#  PLOT 3 — Day-of-Week Average Bar
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  PLOT 3: Average Revenue by Day of Week")
print("-" * 55)

day_avg_df = day_avg.reset_index()
day_avg_df.columns = ['Day', 'Avg_Revenue']

# Sabse acha din green, baaki blue
colors = ['#27ae60' if v == day_avg_df['Avg_Revenue'].max()
          else '#3498db'
          for v in day_avg_df['Avg_Revenue']]

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(day_avg_df['Day'], day_avg_df['Avg_Revenue'],
              color=colors, width=0.6)
for bar, val in zip(bars, day_avg_df['Avg_Revenue']):
    ax.text(bar.get_x() + bar.get_width() / 2,
            val * 1.02,
            f'₹{val/1e5:.1f}L',
            ha='center', fontsize=9)
ax.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title('Average Revenue by Day of Week\n(Green = Best Day)',
             fontsize=13, fontweight='bold')
ax.set_xlabel('Day of Week')
ax.set_ylabel('Average Revenue (Lakhs)')
plt.tight_layout()
plt.savefig('charts/time_03_day_of_week.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/time_03_day_of_week.png")


# ─────────────────────────────────────────
#  PLOT 4 — Monthly Revenue (1 year data)
# ─────────────────────────────────────────

if months_available > 1:
    print("\n" + "-" * 55)
    print("  PLOT 4: Monthly Revenue")
    print("-" * 55)

    peak_idx = monthly['Revenue'].idxmax()
    bar_colors = ['#e74c3c' if i == peak_idx else '#3498db'
                  for i in range(len(monthly))]

    fig, ax = plt.subplots(figsize=(13, 5))
    bars = ax.bar(monthly['Month'], monthly['Revenue'],
                  color=bar_colors, width=0.6)
    for bar, val in zip(bars, monthly['Revenue']):
        ax.text(bar.get_x() + bar.get_width() / 2,
                val * 1.02,
                f'₹{val/1e5:.0f}L',
                ha='center', fontsize=9)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
    ax.set_title('Monthly Revenue — Full Year\n(Red = Peak Month)',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Month')
    ax.set_ylabel('Revenue (Lakhs)')
    plt.tight_layout()
    plt.savefig('charts/time_04_monthly.png', dpi=150)
    plt.show()
    print("  ✅ Saved → charts/time_04_monthly.png")

    # ── PLOT 5 — Quarterly Revenue ──────────────────────────
    print("\n" + "-" * 55)
    print("  PLOT 5: Quarterly Revenue")
    print("-" * 55)

    quarterly = df.groupby('Quarter')['Amount'].sum().reset_index()
    quarterly.columns = ['Quarter', 'Revenue']
    quarterly['Quarter'] = 'Q' + quarterly['Quarter'].astype(str)

    fig, ax = plt.subplots(figsize=(8, 5))
    bar_colors = ['#2ecc71','#e67e22','#e74c3c','#9b59b6']
    bars = ax.bar(quarterly['Quarter'], quarterly['Revenue'],
                  color=bar_colors[:len(quarterly)], width=0.5)
    for bar, val in zip(bars, quarterly['Revenue']):
        ax.text(bar.get_x() + bar.get_width() / 2,
                val * 1.02,
                f'₹{val/1e5:.0f}L',
                ha='center', fontsize=11, fontweight='bold')
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
    ax.set_title('Quarterly Revenue Breakdown',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Quarter')
    ax.set_ylabel('Revenue (Lakhs)')
    plt.tight_layout()
    plt.savefig('charts/time_05_quarterly.png', dpi=150)
    plt.show()
    print("  ✅ Saved → charts/time_05_quarterly.png")

else:
    print("\n  ℹ️  Plots 4 & 5 (Monthly/Quarterly) need full year data.")
    print("     Load 12 monthly files → they will auto-generate.")


# ─────────────────────────────────────────
#  FINAL SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 55)
print("  PHASE 5 COMPLETE — KEY INSIGHTS")
print("=" * 55)
print(f"""
  Date range         : {df['Date'].min().date()} → {df['Date'].max().date()}
  Peak Day           : {peak_day['Date'].date()}  ₹{peak_day['Revenue']/1e5:.1f}L
  Lowest Day         : {low_day['Date'].date()}   ₹{low_day['Revenue']/1e5:.1f}L
  Best Day of Week   : {day_avg.idxmax()}
  Avg Daily Revenue  : ₹{daily['Revenue'].mean()/1e5:.1f}L

  Charts saved       : charts/time_01 to time_0{'5' if months_available > 1 else '3'}

  Next step → run  phase6_insights.py
""")
