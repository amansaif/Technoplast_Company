# ============================================================
#   PHASE 4 — PRODUCT ANALYSIS
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   IS FILE MEIN KYA HOGA:
#   → Top products by revenue and quantity
#   → Price consistency check
#   → Customer-Product matrix (pivot table)
#   → Category-wise product breakdown
#
#   DEPENDENCY: Pehle phase1_data_cleaning.py chalao!
#   RUN: python phase4_product_analysis.py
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
print("  PHASE 4 — PRODUCT ANALYSIS")
print("=" * 55)

df = pd.read_csv("output/clean_data.csv", parse_dates=['Date'])
print(f"\n  ✅ Data loaded → {len(df)} rows, {df['ItemDetails'].nunique()} products")


# ─────────────────────────────────────────
#  STEP 1 — Product Summary Table
# ─────────────────────────────────────────
#
#  Har product ke liye calculate karo:
#  Total Revenue  → kitna paisa aaya is product se
#  Total Qty      → kitna bika
#  Avg Price      → average selling price
#  Num Customers  → kitne alag customers ne kharida
#  Num Orders     → kitne orders mein tha yeh product

print("\n" + "-" * 55)
print("  STEP 1: PRODUCT SUMMARY TABLE")
print("-" * 55)

prod = df.groupby('ItemDetails').agg(
    Total_Revenue  = ('Amount',      'sum'),
    Total_Qty      = ('Qty',         'sum'),
    Avg_Price      = ('Price',       'mean'),
    Min_Price      = ('Price',       'min'),
    Max_Price      = ('Price',       'max'),
    Num_Customers  = ('Particulars', 'nunique'),
    Num_Orders     = ('VchBillNo',   'nunique')
).sort_values('Total_Revenue', ascending=False).round(2)

prod['Revenue_Share%'] = (
    prod['Total_Revenue'] / prod['Total_Revenue'].sum() * 100
).round(2)

print("\n  Top 15 Products by Revenue:")
print(prod.head(15).to_string())


# ─────────────────────────────────────────
#  STEP 2 — Price Consistency Check
# ─────────────────────────────────────────
#
#  Ek hi product alag alag price pe sell ho raha hai?
#  Yeh ho sakta hai agar:
#  → Alag customers ko alag rates diye gaye
#  → Bulk orders pe discount diya
#  → Data entry error hua ho
#
#  Price_Variation = Max_Price - Min_Price
#  Agar variation > 0 → price inconsistency hai

print("\n" + "-" * 55)
print("  STEP 2: PRICE CONSISTENCY CHECK")
print("-" * 55)

prod['Price_Variation'] = prod['Max_Price'] - prod['Min_Price']
inconsistent = prod[prod['Price_Variation'] > 0].sort_values(
    'Price_Variation', ascending=False
)

print(f"\n  Products with price variation: {len(inconsistent)}")
if len(inconsistent) > 0:
    print("\n  Top 10 inconsistent products:")
    print(inconsistent[['Avg_Price','Min_Price','Max_Price',
                         'Price_Variation','Num_Customers']].head(10).to_string())
    print("\n  📌 These products are sold at different prices to different customers.")
    print("     Check if this is intentional (bulk discounts) or data error.")


# ─────────────────────────────────────────
#  STEP 3 — Customer-Product Pivot Table
# ─────────────────────────────────────────
#
#  Pivot table → rows = customers, columns = products,
#                values = revenue
#
#  Isse pata chalta hai:
#  → Kaun customer kaun product kharidta hai?
#  → Cross-selling opportunities kahan hain?
#
#  pivot_table() parameters:
#  index  → row mein kya rakhna hai
#  columns → column mein kya rakhna hai
#  values → cell mein kya value chahiye
#  aggfunc → ek se zyada entries ka sum karo
#  fill_value → NaN ki jagah 0 rakhho

print("\n" + "-" * 55)
print("  STEP 3: CUSTOMER-PRODUCT MATRIX")
print("-" * 55)

# Sirf top products aur top customers lo (warna too large)
top_products  = prod.head(12).index.tolist()
top_customers = (df.groupby('Particulars')['Amount'].sum()
                   .sort_values(ascending=False)
                   .head(12).index.tolist())

df_filtered = df[
    df['ItemDetails'].isin(top_products) &
    df['Particulars'].isin(top_customers)
]

pivot = df_filtered.pivot_table(
    index   = 'Particulars',
    columns = 'ItemDetails',
    values  = 'Amount',
    aggfunc = 'sum',
    fill_value = 0
)

print(f"\n  Matrix shape: {pivot.shape[0]} customers × {pivot.shape[1]} products")
print("  (0 = customer ne woh product nahi kharida)")


# ─────────────────────────────────────────
#  PLOT 1 — Top 10 Products by Revenue
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  PLOT 1: Top 10 Products by Revenue")
print("-" * 55)

top10_rev = prod.head(10).reset_index()

fig, ax = plt.subplots(figsize=(12, 6))
sns.barplot(
    data=top10_rev,
    x='Total_Revenue',
    y='ItemDetails',
    palette='rocket',
    ax=ax
)
ax.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'₹{x/1e5:.0f}L'))
ax.set_title('Top 10 Products by Revenue', fontsize=14, fontweight='bold')
ax.set_xlabel('Total Revenue (Lakhs)')
ax.set_ylabel('Product')
plt.tight_layout()
plt.savefig('charts/prod_01_top_revenue.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/prod_01_top_revenue.png")


# ─────────────────────────────────────────
#  PLOT 2 — Top 10 Products by Quantity
# ─────────────────────────────────────────
#
#  Revenue aur Quantity mein fark ho sakta hai.
#  Ek cheap product zyada bik sakta hai.
#  Ek expensive product kam bik ke bhi zyada revenue de sakta hai.
#  Dono compare karo → pricing strategy samjho.

print("\n" + "-" * 55)
print("  PLOT 2: Top 10 Products by Quantity")
print("-" * 55)

top10_qty = prod.sort_values('Total_Qty', ascending=False).head(10).reset_index()

fig, ax = plt.subplots(figsize=(12, 6))
sns.barplot(
    data=top10_qty,
    x='Total_Qty',
    y='ItemDetails',
    palette='crest',
    ax=ax
)
ax.set_title('Top 10 Products by Quantity Sold',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Total Quantity Sold')
ax.set_ylabel('Product')
plt.tight_layout()
plt.savefig('charts/prod_02_top_qty.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/prod_02_top_qty.png")


# ─────────────────────────────────────────
#  PLOT 3 — Customer × Product Heatmap
# ─────────────────────────────────────────
#
#  Heatmap mein color intensity = revenue amount
#  Dark cell → zyada revenue
#  Light/white cell → kum ya zero revenue
#
#  Isse clearly pata chalta hai:
#  → Kaunse customer kaunsa product prefer karte hain
#  → Cross-selling gaps kahan hain

print("\n" + "-" * 55)
print("  PLOT 3: Customer × Product Heatmap")
print("-" * 55)

# Short names use karo chart ke liye
pivot_display = pivot.copy()
pivot_display.index = [name.split()[0] + '...' if len(name) > 15
                       else name for name in pivot.index]
pivot_display.columns = [col[:20] for col in pivot.columns]
pivot_display = pivot_display / 1e3   # convert to thousands (₹K)

fig, ax = plt.subplots(figsize=(14, 7))
sns.heatmap(
    pivot_display,
    annot=True,          # cell mein value dikhao
    fmt='.0f',           # integer format
    cmap='YlOrRd',       # Yellow → Orange → Red color scale
    linewidths=0.5,
    ax=ax,
    cbar_kws={'label': 'Revenue (₹ Thousands)'}
)
ax.set_title(
    'Customer × Product Revenue Matrix  (₹ Thousands)\n'
    'Dark = High Revenue  |  White = No Purchase',
    fontsize=13, fontweight='bold'
)
ax.set_xlabel('Product')
ax.set_ylabel('Customer')
plt.xticks(rotation=45, ha='right', fontsize=8)
plt.yticks(fontsize=9)
plt.tight_layout()
plt.savefig('charts/prod_03_heatmap.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/prod_03_heatmap.png")


# ─────────────────────────────────────────
#  PLOT 4 — Category-wise Product Count
# ─────────────────────────────────────────

print("\n" + "-" * 55)
print("  PLOT 4: Products per Category")
print("-" * 55)

cat_prod = df.groupby('Category')['ItemDetails'].nunique().reset_index()
cat_prod.columns = ['Category', 'Product_Count']

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(cat_prod['Category'], cat_prod['Product_Count'],
              color=['#4C72B0', '#DD8452'], width=0.4)
for bar, val in zip(bars, cat_prod['Product_Count']):
    ax.text(bar.get_x() + bar.get_width() / 2,
            val + 0.5, str(val), ha='center',
            fontsize=12, fontweight='bold')
ax.set_title('Number of Products per Category',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Category')
ax.set_ylabel('Number of Unique Products')
plt.tight_layout()
plt.savefig('charts/prod_04_category_products.png', dpi=150)
plt.show()
print("  ✅ Saved → charts/prod_04_category_products.png")


# ─────────────────────────────────────────
#  FINAL SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 55)
print("  PHASE 4 COMPLETE — KEY INSIGHTS")
print("=" * 55)
print(f"""
  Total Products         : {len(prod)}
  Top Product (Revenue)  : {prod.index[0]}
  Top Product Revenue    : ₹{prod['Total_Revenue'].iloc[0]/1e5:.1f}L

  Top Product (Qty)      : {prod.sort_values('Total_Qty', ascending=False).index[0]}
  Max Qty Sold           : {prod['Total_Qty'].max():,.0f}

  Price inconsistencies  : {len(inconsistent)} products

  Charts saved           : charts/prod_01 to prod_04

  Next step → run  phase5_time_analysis.py
""")
