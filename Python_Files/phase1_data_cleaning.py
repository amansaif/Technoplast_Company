# ============================================================
#   PHASE 1 — DATA LOADING & CLEANING
#   Vinayak Technoplast | Sales Analysis Project
# ============================================================
#
#   IS FILE MEIN KYA HOGA:
#   → Excel file load karna
#   → Merged cells fix karna
#   → Garbage rows hatana
#   → Data types theek karna
#   → Clean dataset save karna (baaki phases use karenge)
#
#   RUN:  python phase1_data_cleaning.py
# ============================================================

import pandas as pd
import os

# ─────────────────────────────────────────
#  STEP 0 — Settings
# ─────────────────────────────────────────

FILE_PATH  = "5_ListofSalesVouchers_Sample.xlsx"
HEADER_ROW = 5      # Excel mein row 6 pe actual column names hain
                    # Python 0-indexed hota hai → isliye 5

os.makedirs("output", exist_ok=True)   # output/ folder bana do agar nahi hai


# ─────────────────────────────────────────
#  STEP 1 — Raw File Load Karo
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Yeh file Tally se export hui hai. Uski structure thodi
#  alag hoti hai — pehli 5 rows mein company name, address,
#  date range likha hota hai. Actual data row 6 se shuru hota hai.
#
#  SOLUTION:
#  header=5 matlab "row number 6 ko column names maano"
#  (Python 0 se count karta hai → row 6 = index 5)

print("=" * 55)
print("  STEP 1: FILE LOAD")
print("=" * 55)

df_raw = pd.read_excel(FILE_PATH, header=HEADER_ROW)

# Column names manually set karo — original names messy hote hain
df_raw.columns = [
    'Date',        # transaction date
    'VchBillNo',   # voucher / bill number
    'Particulars', # customer name
    'ItemDetails', # product name
    'Qty',         # quantity
    'Unit',        # unit (Pcs, Kgs, Set etc.)
    'Price',       # price per unit
    'Amount'       # total = Qty × Price
]

print(f"  Raw rows loaded   : {len(df_raw)}")
print(f"  Columns           : {df_raw.columns.tolist()}")
print(f"\n  First 5 rows (raw):")
print(df_raw.head(5).to_string())


# ─────────────────────────────────────────
#  STEP 2 — Merged Cells Fix Karo (Forward Fill)
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Tally Excel mein ek voucher ke multiple items hote hain.
#  Lekin Date aur Customer naam sirf PEHLI row mein likha hota hai.
#  Baaki rows mein woh blank (NaN) hota hai.
#
#  EXAMPLE (raw data):
#  Date        | VchBillNo     | Particulars | ItemDetails
#  01-Apr-2025 | VT-01/2025-26 | JSG Innotech | Mud Flap LH   ← Date & Customer hai
#  NaN         | NaN           | NaN          | Mud Flap RH   ← Blank!
#  NaN         | NaN           | NaN          | Mud Flap Front← Blank!
#
#  SOLUTION: ffill() = forward fill
#  Matlab: "jahan NaN ho, uske upar wali value copy kar do"
#
#  AFTER ffill():
#  01-Apr-2025 | VT-01/2025-26 | JSG Innotech | Mud Flap LH
#  01-Apr-2025 | VT-01/2025-26 | JSG Innotech | Mud Flap RH   ← Fixed!
#  01-Apr-2025 | VT-01/2025-26 | JSG Innotech | Mud Flap Front← Fixed!

print("\n" + "=" * 55)
print("  STEP 2: MERGED CELLS FIX (Forward Fill)")
print("=" * 55)

before_nulls = df_raw[['Date','VchBillNo','Particulars']].isnull().sum()
print(f"\n  NaN count BEFORE ffill:")
print(f"    Date        : {before_nulls['Date']}")
print(f"    VchBillNo   : {before_nulls['VchBillNo']}")
print(f"    Particulars : {before_nulls['Particulars']}")

df_raw['Date']        = df_raw['Date'].ffill()
df_raw['VchBillNo']   = df_raw['VchBillNo'].ffill()
df_raw['Particulars'] = df_raw['Particulars'].ffill()

after_nulls = df_raw[['Date','VchBillNo','Particulars']].isnull().sum()
print(f"\n  NaN count AFTER ffill:")
print(f"    Date        : {after_nulls['Date']}")
print(f"    VchBillNo   : {after_nulls['VchBillNo']}")
print(f"    Particulars : {after_nulls['Particulars']}")

print("  ✅ Merged cells fixed!")


# ─────────────────────────────────────────
#  STEP 3 — Numbers ko Numeric Convert Karo
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Excel se load hone ke baad Qty, Price, Amount
#  kabhi kabhi "string" (text) ke roop mein aate hain.
#  String pe math nahi kar sakte.
#  Jaise: "1000" + "200" = "1000200"  ← WRONG (string concat)
#         1000   + 200   = 1200       ← CORRECT (numeric add)
#
#  SOLUTION:
#  pd.to_numeric(..., errors='coerce')
#  → valid number hai to convert karo
#  → invalid (text/garbage) hai to NaN bana do
#     (baad mein NaN rows drop kar denge)

print("\n" + "=" * 55)
print("  STEP 3: NUMERIC CONVERSION")
print("=" * 55)

print(f"\n  Data types BEFORE:")
print(f"    Qty    : {df_raw['Qty'].dtype}")
print(f"    Price  : {df_raw['Price'].dtype}")
print(f"    Amount : {df_raw['Amount'].dtype}")

for col in ['Qty', 'Price', 'Amount']:
    df_raw[col] = pd.to_numeric(df_raw[col], errors='coerce')

print(f"\n  Data types AFTER:")
print(f"    Qty    : {df_raw['Qty'].dtype}")
print(f"    Price  : {df_raw['Price'].dtype}")
print(f"    Amount : {df_raw['Amount'].dtype}")
print("  ✅ Numeric conversion done!")


# ─────────────────────────────────────────
#  STEP 4 — Garbage Rows Hatao
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Excel file mein 2 types ke garbage rows hote hain:
#
#  Type A — Blank rows:
#  Kuch rows mein Amount, Qty, ItemDetails teen NaN hote hain.
#  Yeh empty rows hain — koi kaam ke nahi.
#
#  Type B — "Total" summary rows:
#  Tally automatically "Total : 50000" jaisi rows add karta hai.
#  Yeh actual transaction nahi hai — sirf sum hai.
#  Inhe rakhne se revenue DOUBLE count ho jaata hai!
#
#  SOLUTION:
#  dropna() → NaN wali rows drop karo
#  ~ operator → "NOT" matlab ulta karo
#  .str.strip().str.lower().eq('total') → "Total" check karo

print("\n" + "=" * 55)
print("  STEP 4: GARBAGE ROWS REMOVE")
print("=" * 55)

rows_before = len(df_raw)

# Blank rows hatao
df_clean = df_raw.dropna(subset=['Amount', 'Qty', 'ItemDetails']).copy()

# "Total" summary rows hatao
total_rows = df_clean[
    df_clean['ItemDetails'].astype(str).str.strip().str.lower().eq('total')
]
print(f"\n  'Total' summary rows found: {len(total_rows)}")
df_clean = df_clean[
    ~df_clean['ItemDetails'].astype(str).str.strip().str.lower().eq('total')
]

rows_after = len(df_clean)
print(f"\n  Rows BEFORE cleaning : {rows_before}")
print(f"  Rows AFTER  cleaning : {rows_after}")
print(f"  Rows removed         : {rows_before - rows_after}")
print("  ✅ Garbage rows removed!")


# ─────────────────────────────────────────
#  STEP 5 — Unit Column Standardize Karo
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Same cheez alag alag tarike se likhi hai:
#  'Pcs.' , 'PCS'  → dono matlab Pieces
#  'Kgs.' , 'KGS'  → dono matlab Kilograms
#
#  Agar standardize nahi kiya to groupby mein alag
#  categories bana lega — galat analysis hoga.
#
#  SOLUTION: Dictionary mapping use karo

print("\n" + "=" * 55)
print("  STEP 5: UNIT STANDARDIZATION")
print("=" * 55)

print(f"\n  Unique units BEFORE: {df_clean['Unit'].unique()}")

unit_map = {
    'Pcs.' : 'Pcs',
    'PCS'  : 'Pcs',
    'Kgs.' : 'Kgs',
    'KGS'  : 'Kgs',
    'Nos'  : 'Nos',
    'Set'  : 'Set'
}
# map() → dictionary ke hisaab se replace karo
# fillna() → jo nahi mila use as-is rakhho
df_clean['Unit'] = df_clean['Unit'].map(unit_map).fillna(df_clean['Unit'])

print(f"  Unique units AFTER : {df_clean['Unit'].unique()}")
print("  ✅ Units standardized!")


# ─────────────────────────────────────────
#  STEP 6 — Date Column Fix + Time Columns Add Karo
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Date column abhi bhi object/string type mein hai.
#  String se Month, Year, DayName extract nahi kar sakte.
#
#  SOLUTION:
#  pd.to_datetime() → proper datetime format mein convert karo
#  Phir .dt accessor use karke helper columns banao.
#  Yeh columns baad ke analysis mein kaam aayenge.

print("\n" + "=" * 55)
print("  STEP 6: DATE PARSING + HELPER COLUMNS")
print("=" * 55)

df_clean['Date'] = pd.to_datetime(df_clean['Date'], errors='coerce')
df_clean = df_clean.dropna(subset=['Date'])

# Helper columns — time-based analysis ke liye
df_clean['Day']      = df_clean['Date'].dt.day            # 1–31
df_clean['Month']    = df_clean['Date'].dt.month          # 1–12
df_clean['MonthName']= df_clean['Date'].dt.strftime('%b') # Jan, Feb...
df_clean['Year']     = df_clean['Date'].dt.year           # 2025
df_clean['Quarter']  = df_clean['Date'].dt.quarter        # 1, 2, 3, 4
df_clean['Week']     = df_clean['Date'].dt.isocalendar().week.astype(int)
df_clean['DayName']  = df_clean['Date'].dt.day_name()     # Monday, Tuesday...

print(f"\n  Date range : {df_clean['Date'].min().date()} → {df_clean['Date'].max().date()}")
print(f"  New columns added: Day, Month, MonthName, Year, Quarter, Week, DayName")
print("  ✅ Dates parsed!")


# ─────────────────────────────────────────
#  STEP 7 — Business Category Column Add Karo
# ─────────────────────────────────────────
#
#  PROBLEM:
#  Vinayak 2 types ka business karta hai:
#  1. Raw Material → PC, ABS, Nylon (sold in Kgs — plastic pellets)
#  2. Auto Parts   → Mud Flap, Housing, Lens (sold in Pcs — finished products)
#
#  In dono ka analysis alag hona chahiye.
#  But dataset mein koi alag column nahi hai.
#
#  SOLUTION:
#  Rule-based classification:
#  → Unit == 'Kgs' hai to → Raw Material
#  → Item name mein PC/ABS/Nylon words hain to → Raw Material
#  → Baaki sab → Auto Parts

print("\n" + "=" * 55)
print("  STEP 7: BUSINESS CATEGORY CLASSIFICATION")
print("=" * 55)

RAW_KEYWORDS = [
    'POLYCARBONATE', 'ABS', 'NYLON', 'POLYPROPYLENE',
    'MASTERBATCH', 'AIR BUBBLE', 'STENCIL', 'C.R SHEET',
    'CONSUMABLE', 'PP BAG'
]

def classify_category(row):
    # Rule 1: Kgs mein bik raha hai → definitely raw material
    if row['Unit'] == 'Kgs':
        return 'Raw Material'
    # Rule 2: Item name mein raw material keyword hai
    item = str(row['ItemDetails']).upper()
    if any(keyword in item for keyword in RAW_KEYWORDS):
        return 'Raw Material'
    # Rule 3: Baaki sab → finished auto parts
    return 'Auto Parts'

df_clean['Category'] = df_clean.apply(classify_category, axis=1)

cat_counts = df_clean['Category'].value_counts()
print(f"\n  Category distribution:")
for cat, count in cat_counts.items():
    rev = df_clean[df_clean['Category'] == cat]['Amount'].sum()
    print(f"    {cat:<15} : {count:>4} rows  |  ₹{rev/1e5:.1f}L revenue")

print("  ✅ Category column added!")


# ─────────────────────────────────────────
#  STEP 8 — Clean Dataset Save Karo
# ─────────────────────────────────────────
#
#  Baaki teen phases (Customer, Product, Time)
#  is cleaned file ko load karenge.
#  Baar baar cleaning nahi karni padegi.

print("\n" + "=" * 55)
print("  STEP 8: SAVE CLEAN DATASET")
print("=" * 55)

SAVE_PATH = "output/clean_data.csv"
df_clean.to_csv(SAVE_PATH, index=False)

print(f"\n  ✅ Clean dataset saved → {SAVE_PATH}")
print(f"\n  Final shape : {df_clean.shape}")
print(f"  Columns     : {df_clean.columns.tolist()}")


# ─────────────────────────────────────────
#  FINAL SUMMARY
# ─────────────────────────────────────────

print("\n" + "=" * 55)
print("  PHASE 1 COMPLETE — SUMMARY")
print("=" * 55)
print(f"""
  Raw rows loaded       : {len(df_raw)}
  Clean rows remaining  : {len(df_clean)}
  Rows removed          : {len(df_raw) - len(df_clean)}

  Date range            : {df_clean['Date'].min().date()} → {df_clean['Date'].max().date()}
  Total Revenue         : ₹{df_clean['Amount'].sum():,.0f}
  Unique Customers      : {df_clean['Particulars'].nunique()}
  Unique Products       : {df_clean['ItemDetails'].nunique()}
  Unique Vouchers       : {df_clean['VchBillNo'].nunique()}

  Next step → run  phase2_eda.py
""")
