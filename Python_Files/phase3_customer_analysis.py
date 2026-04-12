# ============================================================
#   PHASE 3 — CUSTOMER ANALYSIS
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   IS FILE MEIN KYA HOGA:
#   → Top customers by revenue
#   → Order frequency per customer
#   → Average order value
#   → Customer segmentation (High Value / Frequent / One-time)
#   → Revenue concentration risk
#
#   DEPENDENCY: Pehle phase1_data_cleaning.py chalao!
#   RUN: python phase3_customer_analysis.py
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.family'] = 'DejaVu Sans'

print("=" * 55)
print("  PHASE 3 — CUSTOMER ANALYSIS")
print("=" * 55)

df = pd.read_csv("output/clean_data.csv", parse_dates=['Date'])
print(f"\n  ✅ Data loaded → {len(df)} rows, {df['Particulars'].nunique()} customers")


# ─────────────────────────────────────────
#  STEP 1 — Customer Summary Table Banao
# ─────────────────────────────────────────
#
#  groupby('Particulars') → har customer ke liye group banao
#  agg() → har group pe alag alag calculations karo:
#
#  'sum'     → sab values jodd do         (Total Revenue)
#  'nunique' → unique values count karo   (Unique Vouchers)
#  'mean'    → average nikalo             (Avg Order Value)
#  'count'   → total rows count karo      (Total Line Items)
#
#  nunique vs count difference:
#  Ek voucher mein 5 products ho sakte hain.
#  count → 5 line items
#  nunique(VchBillNo) → 1 voucher (unique order)

print("\n" + "-" * 55)
print("  STEP 1: CUSTOMER SUMMARY TABLE")
print("-" * 55)

cust = df.groupby('Particulars').agg(
    Total_Revenue   = ('Amount',      'sum'),
    Num_Orders      = ('VchBillNo',   'nunique'),   # unique vouchers = orders
    Num_Products    = ('ItemDetails', 'nunique'),   # kitne alag products kharide
    Avg_Order_Value = ('Amount',      'mean'),      # ek transaction ka avg
    Total_Qty       = ('Qty',         'sum')
).sort_values('Total_Revenue', ascending=False).round(2)

# Revenue share % column add karo
cust['Revenue_Share%'] = (
    cust['Total_Revenue'] / cust['Total_Revenue'].sum() * 100
).round(1)

print("\n  Top 10 Customers:")
print(cust.head(10).to_string())


# ─────────────────────────────────────────
#  STEP 2 — Customer Segmentation
# ─────────────────────────────────────────
#
#  Sabhi customers ek jaise nahi hote.
#  Unhe 3 buckets mein daalo:
#
#  HIGH VALUE  → Revenue top 20% customers
#               (company ka main income source)
#
#  FREQUENT    → Orders zyada, revenue medium
#               (loyal customers — relationships important)
#
#  ONE-TIME    → Sirf 1-2 orders
#               (new ya irregular customers)
#
#  Yeh segmentation business decisions mein help karta hai:
#  → High Value: Special discounts do, retain karo
#  → Frequent: Service quality maintain karo
#  → One-time: Follow-up karo, convert karo

print("\n" + "-" * 55)
print("  STEP 2: CUSTOMER SEGMENTATION")
print("-" * 55)

# Threshold values nikalo
rev_threshold   = cust['Total_Revenue'].quantile(0.80)  # top 20%
order_threshold = cust['Num_Orders'].quantile(0.75)     # top 25% frequent

def segment_customer(row):
    if row['Total_Revenue'] >= rev_threshold:
        return 'High Value'
    elif row['Num_Orders'] >= order_threshold:
        return 'Frequent Buyer'
    elif row['Num_Orders'] == 1:
        return 'One-Time'
    else:
        return 'Regular'

cust['Segment'] = cust.apply(segment_customer, axis=1)

seg_summary = cust.groupby('Segment').agg(
    Num_Customers = ('Total_Revenue', 'count'),
    Total_Revenue = ('Total_Revenue', 'sum')
).sort_values('Total_Revenue', ascending=False)
seg_summary['Rev_%'] = (
    seg_summary['Total_Revenue'] / seg_summary['Total_Revenue'].sum() * 100
).round(1)

print("\n  Customer Segments:")
print(seg_summary.to_string())

print("\n  Segment-wise customers:")
for seg in cust['Segment'].unique():
    customers = cust[cust['Segment'] == seg].index.tolist()
    print(f"\n  [{seg}]")
    for c in customers:
        print(f"    → {c}")


# ─────────────────────────────────────────
#  STEP 3 — Revenue Concentration Risk
# ─────────────────────────────────────────
#
#  Agar company ka 80% revenue sirf 2-3 customers
#  se aata hai to yeh BUSINESS RISK hai.
#
#  Agar woh customer chale gaye → company ko bada loss
#
#  Cumulative revenue calculate karo:
#  cumsum() → running total nikalta hai
#  EXAMPLE:
#  Customer A: 40L  → cumulative: 40L  (40%)
#  Customer B: 30L  → cumulative: 70L  (70%)
#  Customer C: 20L  → cumulative: 90L  (90%)

print("\n" + "-" * 55)
print("  STEP 3: REVENUE CONCENTRATION ANALYSIS")
print("-" * 55)

cust_sorted = cust.sort_values('Total_Revenue', ascending=False).copy()
cust_sorted['Cumulative_Revenue'] = cust_sorted['Total_Revenue'].cumsum()
cust_sorted['Cumulative_%'] = (
    cust_sorted['Cumulative_Revenue'] / cust_sorted['Total_Revenue'].sum() * 100
).round(1)

print("\n  Cumulative Revenue Concentration:")
print(f"  {'Rank':<5} {'Customer':<40} {'Revenue':>12} {'Cum %':>8}")
print("  " + "-" * 70)
for rank, (name, row) in enumerate(cust_sorted.head(10).iterrows(), 1):
    flag = " ⚠️" if row['Cumulative_%'] <= 80 else ""
    print(f"  {rank:<5} {name[:38]:<40} ₹{row['Total_Revenue']/1e5:>7.1f}L"
          f"  {row['Cumulative_%']:>6.1f}%{flag}")

top2_pct = cust_sorted.head(2)['Revenue_Share%'].sum()
print(f"\n  📌 Top 2 customers = {top2_pct:.1f}% of total revenue")
if top2_pct > 50:
    print("     ⚠️  HIGH RISK: Over 50% revenue from just 2 customers!")


# ─────────────────────────────────────────
#  PLOT 1 — Top 10 Customers by Revenue
# ─────────────────────────────────────────
#
#  barh → horizontal bar chart
#  Horizontal isliye kyunki customer names long hote hain —
#  vertical mein overlap ho jaate

print("\n" + "-" * 55)
print("  PLOT 1: Top 10 Customers by Revenue")
print("-" * 55)

top10 = cust.head(10).reset_index()

fig, ax = plt.subplots(figsize=(12, 6))
colors = ['#c0392b' if s == 'High Value'
          else '#2980b9' if s == 'Frequent Buyer'
          else '#27ae60'
          for s in top10['Segment']]

bars = ax.barh(top10['Particulars'][::-1],
               top10['Total_Revenue'][::-1],
               color=colors[::-1])

# Revenue label bar ke baad
for bar, val in zip(bars, top10['Total_Revenue'][::-1]):
    ax.text(bar.get_width() + top10['Total_Revenue'].max() * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f'₹{val/1e5:.1f}L', va='center', fontsize=9)

ax.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title('Top 10 Customers by Revenue', fontsize=14, fontweight='bold')
ax.set_xlabel('Total Revenue (Lakhs)')

# Legend add karo
from matplotlib.patches import Patch
legend = [
    Patch(color='#c0392b', label='High Value'),
    Patch(color='#2980b9', label='Frequent Buyer'),
    Patch(color='#27ae60', label='Regular')
]
ax.legend(handles=legend, loc='lower right')
plt.tight_layout()
plt.savefig('charts/cust_01_top_revenue.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/cust_01_top_revenue.png")


# ─────────────────────────────────────────
#  PLOT 2 — Order Frequency Bar Chart
# ─────────────────────────────────────────
#
#  Sabse zyada baar order karne wale customers kaun hain?
#  (Revenue nahi — sirf number of vouchers)

print("\n" + "-" * 55)
print("  PLOT 2: Order Frequency per Customer")
print("-" * 55)

top_freq = cust.sort_values('Num_Orders', ascending=False).head(10).reset_index()

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(top_freq['Particulars'][::-1],
               top_freq['Num_Orders'][::-1],
               color='#16a085')
for bar, val in zip(bars, top_freq['Num_Orders'][::-1]):
    ax.text(bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            str(int(val)), va='center', fontsize=9)
ax.set_title('Top 10 Customers by Order Frequency',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Number of Orders (Vouchers)')
plt.tight_layout()
plt.savefig('charts/cust_02_order_frequency.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/cust_02_order_frequency.png")


# ─────────────────────────────────────────
#  PLOT 3 — Bubble Chart: Frequency vs Revenue
# ─────────────────────────────────────────
#
#  Bubble chart 3 dimensions ek saath dikhata hai:
#  X-axis → Order Frequency (kitni baar order kiya)
#  Y-axis → Total Revenue (kitna paisa diya)
#  Bubble Size → Average Order Value (ek order kitne ka)
#
#  4 types ke customers dikh sakte hain:
#  Top-Right  → Frequent + High Revenue = BEST customers
#  Top-Left   → Rare but High Revenue = Big ticket buyers
#  Bottom-Right → Frequent but Low Revenue = Small buyers
#  Bottom-Left  → Low everything = Inactive customers

print("\n" + "-" * 55)
print("  PLOT 3: Bubble Chart")
print("-" * 55)

fig, ax = plt.subplots(figsize=(13, 7))
sc = ax.scatter(
    cust['Num_Orders'],
    cust['Total_Revenue'],
    s   = cust['Avg_Order_Value'] / 300,   # bubble size ∝ avg order
    c   = cust['Total_Revenue'],
    cmap='YlOrRd',
    alpha=0.75,
    edgecolors='gray',
    linewidths=0.5
)
# Top 8 customers label karo
for name, row in cust.head(8).iterrows():
    short_name = name.split()[0]
    ax.annotate(
        short_name,
        (row['Num_Orders'], row['Total_Revenue']),
        xytext=(6, 4), textcoords='offset points',
        fontsize=8, color='#222'
    )

plt.colorbar(sc, label='Total Revenue (₹)')
ax.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title(
    'Customer Map: Order Frequency vs Revenue\n'
    '(Bubble size = Avg Order Value)',
    fontsize=13, fontweight='bold')
ax.set_xlabel('Number of Orders (Frequency)')
ax.set_ylabel('Total Revenue (Lakhs)')
plt.tight_layout()
plt.savefig('charts/cust_03_bubble_chart.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/cust_03_bubble_chart.png")


# ─────────────────────────────────────────
#  PLOT 4 — Customer Segment Pie Chart
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  PLOT 4: Customer Segment Distribution")
print("-" * 55)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

seg_count = cust['Segment'].value_counts()
seg_rev   = cust.groupby('Segment')['Total_Revenue'].sum()

# Customer count pie
axes[0].pie(seg_count, labels=seg_count.index, autopct='%1.0f%%',
            colors=['#e74c3c','#3498db','#2ecc71','#f39c12'],
            startangle=90, textprops={'fontsize': 11})
axes[0].set_title('Customer Count by Segment', fontweight='bold')

# Revenue pie
axes[1].pie(seg_rev, labels=seg_rev.index, autopct='%1.1f%%',
            colors=['#e74c3c','#3498db','#2ecc71','#f39c12'],
            startangle=90, textprops={'fontsize': 11})
axes[1].set_title('Revenue by Segment', fontweight='bold')

plt.suptitle('Customer Segmentation Overview',
             fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('charts/cust_04_segments.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/cust_04_segments.png")


# ─────────────────────────────────────────
#  FINAL SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 55)
print("  PHASE 3 COMPLETE — KEY INSIGHTS")
print("=" * 55)
print(f"""
  Total Customers        : {len(cust)}
  Top Customer           : {cust.index[0]}
  Top Customer Revenue   : ₹{cust['Total_Revenue'].iloc[0]/1e5:.1f}L
  Top 2 Revenue Share    : {top2_pct:.1f}%

  Most Frequent Buyer    : {cust.sort_values('Num_Orders', ascending=False).index[0]}
  Max Orders by 1 cust   : {cust['Num_Orders'].max()}

  Charts saved           : charts/cust_01 to cust_04

  Next step → run  phase4_product_analysis.py
""")
