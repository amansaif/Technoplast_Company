# ============================================================
#   PHASE 2 — BASIC EDA (Exploratory Data Analysis)
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   EDA kya hota hai?
#   Data ko "explore" karna — befor deep analysis ke.
#   Jaise koi naya city mein jaata hai to pehle map dekhta hai,
#   waise hi data dekhne se pehle uska overview samjhte hain.
#
#   IS FILE MEIN KYA HOGA:
#   → Dataset ka overview (shape, types, nulls)
#   → Basic statistics (mean, max, min)
#   → Revenue distribution
#   → Category-wise breakdown
#   → Missing value check
#
#   DEPENDENCY: Pehle phase1_data_cleaning.py chalao!
#   RUN: python phase2_eda.py
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.family'] = 'DejaVu Sans'

# ─────────────────────────────────────────
#  LOAD CLEAN DATA
# ─────────────────────────────────────────
#
#  Phase 1 ne output/clean_data.csv save ki thi.
#  Wahi load karo — baar baar cleaning mat karo.

print("=" * 55)
print("  PHASE 2 — BASIC EDA")
print("=" * 55)

df = pd.read_csv("output/clean_data.csv", parse_dates=['Date'])
print(f"\n  ✅ Clean data loaded → {df.shape[0]} rows, {df.shape[1]} columns")


# ─────────────────────────────────────────
#  EDA 1 — Dataset Overview
# ─────────────────────────────────────────
#
#  df.info() → column names, data types, non-null count
#  Isse pata chalta hai:
#  → Kaunse columns mein data hai
#  → Kaunse columns numeric hain
#  → Memory usage kitni hai

print("\n" + "-" * 55)
print("  EDA 1: DATASET OVERVIEW")
print("-" * 55)
print()
df.info()


# ─────────────────────────────────────────
#  EDA 2 — Missing Values Check
# ─────────────────────────────────────────
#
#  Real datasets mein missing values hote hain.
#  Unhe pehle dhundho, phir decide karo:
#  → Drop karo (agar bahut kum rows affected hain)
#  → Fill karo (agar pattern se value guess ho sake)
#  → As-is rakhho (agar analysis pe affect nahi karta)

print("\n" + "-" * 55)
print("  EDA 2: MISSING VALUES")
print("-" * 55)

null_counts = df.isnull().sum()
null_pct    = (null_counts / len(df) * 100).round(2)

null_df = pd.DataFrame({
    'Missing Count' : null_counts,
    'Missing %'     : null_pct
})
print()
print(null_df[null_df['Missing Count'] > 0].to_string()
      if null_counts.sum() > 0
      else "  ✅ No missing values found!")


# ─────────────────────────────────────────
#  EDA 3 — Basic Statistics
# ─────────────────────────────────────────
#
#  describe() → 8 statistics ek saath:
#  count  → total non-null rows
#  mean   → average value
#  std    → standard deviation (kitna spread hai data)
#  min    → sabse choti value
#  25%    → 25th percentile (Q1)
#  50%    → median (middle value)
#  75%    → 75th percentile (Q3)
#  max    → sabse badi value
#
#  std bahut zyada hai? → Data mein bahut variation hai
#  mean >> median?      → Kuch bahut bade values hain (outliers)

print("\n" + "-" * 55)
print("  EDA 3: DESCRIPTIVE STATISTICS")
print("-" * 55)
print()
stats = df[['Qty', 'Price', 'Amount']].describe().round(2)
print(stats.to_string())

# Insights from stats
print(f"""
  📌 Key Observations:
  → Avg transaction value : ₹{df['Amount'].mean():,.0f}
  → Max transaction value : ₹{df['Amount'].max():,.0f}
  → Median transaction    : ₹{df['Amount'].median():,.0f}
  → (Mean >> Median means some very large orders exist)
""")


# ─────────────────────────────────────────
#  EDA 4 — Revenue by Category
# ─────────────────────────────────────────
#
#  groupby() → ek column ke hisaab se group karo
#  agg()     → har group pe calculation karo
#
#  Yahan hum Category ke hisaab se:
#  → Total revenue
#  → Total quantity
#  → Voucher count
#  → Revenue percentage
#  calculate kar rahe hain

print("\n" + "-" * 55)
print("  EDA 4: REVENUE BY CATEGORY")
print("-" * 55)

cat_summary = df.groupby('Category').agg(
    Total_Revenue  = ('Amount',    'sum'),
    Total_Qty      = ('Qty',       'sum'),
    Num_Vouchers   = ('VchBillNo', 'nunique'),
    Num_Products   = ('ItemDetails','nunique')
).round(2)

cat_summary['Revenue_%'] = (
    cat_summary['Total_Revenue'] / cat_summary['Total_Revenue'].sum() * 100
).round(1)

print()
print(cat_summary.to_string())


# ─────────────────────────────────────────
#  EDA 5 — Unit-wise Breakdown
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  EDA 5: UNIT-WISE REVENUE")
print("-" * 55)

unit_rev = (df.groupby('Unit')['Amount']
              .sum()
              .sort_values(ascending=False))
print()
for unit, rev in unit_rev.items():
    bar = '█' * int(rev / unit_rev.max() * 25)
    print(f"  {unit:<6} {bar:<25}  ₹{rev/1e5:.1f}L")


# ─────────────────────────────────────────
#  PLOT 1 — Amount Distribution (Histogram)
# ─────────────────────────────────────────
#
#  Histogram kya hota hai?
#  → X-axis: Amount ki value range
#  → Y-axis: Kitne transactions us range mein hain
#
#  Isse pata chalta hai:
#  → Zyaadatar transactions kitne ka hote hain?
#  → Kuch bahut bade transactions hain kya? (outliers)
#
#  Note: log scale use kar rahe hain kyunki
#  kuch orders bahut bade hain (1.7Cr!) jo chart
#  ko squish kar dete hain

print("\n" + "-" * 55)
print("  PLOT 1: Amount Distribution (Histogram)")
print("-" * 55)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Normal scale
axes[0].hist(df['Amount'], bins=50, color='steelblue',
             edgecolor='white', linewidth=0.5)
axes[0].set_title('Transaction Amount Distribution', fontweight='bold')
axes[0].set_xlabel('Amount (₹)')
axes[0].set_ylabel('Number of Transactions')
axes[0].xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))

# Log scale — outliers handle karne ke liye
axes[1].hist(df['Amount'], bins=50, color='coral',
             edgecolor='white', linewidth=0.5)
axes[1].set_yscale('log')   # Y-axis ko log scale banao
axes[1].set_title('Transaction Amount (Log Scale)', fontweight='bold')
axes[1].set_xlabel('Amount (₹)')
axes[1].set_ylabel('Count (log scale)')
axes[1].xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))

plt.suptitle('How are transaction amounts spread?',
             fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('charts/eda_01_amount_distribution.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/eda_01_amount_distribution.png")


# ─────────────────────────────────────────
#  PLOT 2 — Category Revenue Split (Pie + Bar)
# ─────────────────────────────────────────
#
#  Pie chart → proportion dikhata hai (% share)
#  Bar chart → absolute value dikhata hai (actual ₹)
#  Dono saath dikhao → full picture milta hai

print("\n" + "-" * 55)
print("  PLOT 2: Category Revenue Split")
print("-" * 55)

cat_rev = df.groupby('Category')['Amount'].sum()

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Pie chart
axes[0].pie(
    cat_rev,
    labels=cat_rev.index,
    autopct='%1.1f%%',       # percentage dikhao
    colors=['#4C72B0', '#DD8452'],
    startangle=90,
    textprops={'fontsize': 12}
)
axes[0].set_title('Revenue Share (%)', fontweight='bold')

# Bar chart
bars = axes[1].bar(cat_rev.index, cat_rev.values,
                   color=['#4C72B0', '#DD8452'], width=0.4)
axes[1].yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
# Bar ke upar value label lagao
for bar, val in zip(bars, cat_rev.values):
    axes[1].text(bar.get_x() + bar.get_width() / 2,
                 val * 1.02,
                 f'₹{val/1e5:.1f}L',
                 ha='center', fontsize=11, fontweight='bold')
axes[1].set_title('Absolute Revenue (₹)', fontweight='bold')
axes[1].set_ylabel('Revenue (Lakhs)')

plt.suptitle('Raw Material vs Auto Parts Revenue',
             fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('charts/eda_02_category_split.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/eda_02_category_split.png")


# ─────────────────────────────────────────
#  PLOT 3 — Unit-wise Revenue (Bar Chart)
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  PLOT 3: Unit-wise Revenue")
print("-" * 55)

unit_df = unit_rev.reset_index()
unit_df.columns = ['Unit', 'Revenue']

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(unit_df['Unit'], unit_df['Revenue'],
              color=sns.color_palette("Set2", len(unit_df)),
              width=0.5, edgecolor='white')
for bar, val in zip(bars, unit_df['Revenue']):
    ax.text(bar.get_x() + bar.get_width() / 2,
            val * 1.02,
            f'₹{val/1e5:.1f}L',
            ha='center', fontsize=10)
ax.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title('Revenue by Unit Type', fontsize=14, fontweight='bold')
ax.set_xlabel('Unit')
ax.set_ylabel('Revenue (Lakhs)')
plt.tight_layout()
plt.savefig('charts/eda_03_unit_revenue.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/eda_03_unit_revenue.png")


# ─────────────────────────────────────────
#  FINAL SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 55)
print("  PHASE 2 COMPLETE — SUMMARY")
print("=" * 55)
print(f"""
  Total Revenue     : ₹{df['Amount'].sum():,.0f}
  Avg Transaction   : ₹{df['Amount'].mean():,.0f}
  Max Transaction   : ₹{df['Amount'].max():,.0f}
  Months in data    : {df['Month'].nunique()}

  Charts saved      : charts/eda_01 to eda_03

  Next step → run  phase3_customer_analysis.py
""")
