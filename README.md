# 📦 Sales Performance & Distribution Analysis
### Vinayak Technoplast — Minor Project-II | BCA (AI & Data Science), Semester 4

![Python](https://img.shields.io/badge/Python-3.14+-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange)
![Excel](https://img.shields.io/badge/Data%20Source-MS%20Excel-217346?logo=microsoft-excel&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Progress-yellow)

---

## 🏢 About the Organization

**Vinayak Technoplast** is a plastic injection molding company based in **Nangloi, New Delhi**. The company manufactures and distributes plastic components operating across **two business segments:**

- 🔩 **Auto Parts** — Mud flaps, lamp housings, lenses, handles *(sold in Pcs/Nos/Set)*
- 🧪 **Raw Material** — Polycarbonate, ABS, Nylon, Polypropylene *(sold in Kgs)*

---

## 📌 Project Overview

This project is submitted as part of the **Minor Project-II** component of the **BCA (AI & Data Science)** program at **K.R. Mangalam University, Gurugram**.

Our team worked on an **industry-based problem** — analyzing the real sales data of Vinayak Technoplast to uncover meaningful business insights around sales performance and distribution patterns.

The project uses **1 full year of real transactional sales data (2024–2025)** provided by Vinayak Technoplast, enabling comprehensive yearly trend analysis and seasonal pattern detection.

**The analysis focuses on:**
- Analyzing sales performance using data analysis techniques
- Identifying top performing products and sales trends
- Studying customer purchasing patterns
- Visualizing sales data for better decision making
- Developing an analytical framework applied to Vinayak Technoplast's real sales data

---

## 👥 Team

| Roll No. | Name |
|----------|------|
| 2401201145 | Mohd Aman *(Team Lead)* |
| 2401201185 | Aalok Kumar Singh |
| 2401201198 | Riya Singhal |
| 2401201155 | Lakshay Jain |

**Industry Mentor:** Mr. Deo Kumar Singh *(Vinayak Technoplast)*

**Faculty Mentor:** Mr. Suman Kumar Das *(K.R. Mangalam University)*

---

## 🎓 Academic Details

| Field | Details |
|-------|---------|
| University | K.R. Mangalam University, Gurugram |
| Program | BCA with Specialization in AI & Data Science |
| Year / Semester | 2nd Year, Semester 4 |
| Subject | Minor Project-II |
| Project Type | Industry-Based Project |

---

## 📂 Dataset Description

> ⚠️ **Note:** Raw data is **not included** in this repository due to business confidentiality. The dataset was provided by Vinayak Technoplast from their internal Tally ERP records.

### Dataset Source

| Property | Details |
|----------|---------|
| Format | Microsoft Excel (`.xlsx`) — Tally ERP Export |
| Provided by | Vinayak Technoplast via Industry Mentor |
| Period | Full Year — April 2024 to March 2025 |
| Monthly Files | 12 files combined for complete analysis |

### Dataset Structure (Columns)

| Column | Description |
|--------|-------------|
| `Date` | Transaction date |
| `Vch/Bill No` | Voucher / Bill number (unique invoice ID) |
| `Particulars` | Customer / party name |
| `Item Details` | Product sold |
| `Qty.` | Units sold |
| `Unit` | Unit of measurement (Pcs, Kgs, Set, Nos) |
| `Price` | Price per unit (₹) |
| `Amount` | Total transaction value = Qty × Price (₹) |

### Real Data Challenges Handled

| Problem | How We Fixed It |
|---------|----------------|
| Merged cells in Excel → blank rows | `ffill()` — forward fill Date, VchBillNo, Particulars |
| Numbers stored as text | `pd.to_numeric(..., errors='coerce')` |
| Tally subtotal "Total" rows | Filtered out to avoid double counting revenue |
| Inconsistent units (`Pcs.` vs `PCS`) | Dictionary mapping → unified labels |
| No business category column | Rule-based classification (Raw Material / Auto Parts) |

---

## 🔍 Methodology

The project follows a structured **6-phase data analysis workflow:**

```
Phase 1 → Data Cleaning & Preprocessing
Phase 2 → Exploratory Data Analysis (EDA)
Phase 3 → Customer Analysis
Phase 4 → Product Analysis
Phase 5 → Time Trend Analysis
Phase 6 → Business Insight Generation
```

### Key Techniques Used

- Descriptive Statistics (mean, median, std, IQR)
- Outlier Detection using IQR Method
- Customer Segmentation (High Value / Frequent / Regular / One-Time)
- Revenue Concentration Analysis (Pareto pattern)
- Time-Series Trend Visualization with Moving Averages
- Customer × Product Pivot Matrix (Heatmap)
- Seasonal & Day-of-Week Pattern Detection

---

## 📊 Visualizations Generated

| Phase | Charts |
|-------|--------|
| EDA | Amount distribution histogram, Category revenue split, Unit-wise revenue |
| Customer | Top 10 customers bar chart, Order frequency, Bubble chart (Frequency vs Revenue), Segment pie |
| Product | Top products by revenue, Top products by quantity, Customer × Product heatmap |
| Time Trends | Daily trend + 7-day moving average, Weekly heatmap, Day-of-week pattern, Monthly & quarterly breakdown |
| Final | Executive summary dashboard |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.14+ | Core programming language |
| Pandas | Data manipulation & cleaning |
| NumPy | Numerical computation |
| Matplotlib | Data visualization |
| Seaborn | Statistical plots |
| Jupyter Notebook | Analysis environment |
| Microsoft Excel | Data source (Tally ERP export) |

---

## 📁 Repository Structure

```
📦 vinayak-technoplast-sales-analysis/
 ┣ 📂 notebooks/
 ┃ ┣ 📜 phase1_data_cleaning.ipynb
 ┃ ┣ 📜 phase2_eda.ipynb
 ┃ ┣ 📜 phase3_customer_analysis.ipynb
 ┃ ┣ 📜 phase4_product_analysis.ipynb
 ┃ ┣ 📜 phase5_time_analysis.ipynb
 ┃ ┗ 📜 phase6_insights.ipynb
 ┣ 📂 scripts/
 ┃ ┣ 📜 phase1_data_cleaning.py
 ┃ ┣ 📜 phase2_eda.py
 ┃ ┣ 📜 phase3_customer_analysis.py
 ┃ ┣ 📜 phase4_product_analysis.py
 ┃ ┣ 📜 phase5_time_analysis.py
 ┃ ┗ 📜 phase6_insights.py
 ┣ 📂 data/
 ┃ ┗ 📜 (not included — confidential company data)
 ┣ 📂 output/
 ┃ ┗ 📜 clean_data.csv         ← generated by Phase 1
 ┣ 📂 charts/
 ┃ ┗ 📜 (all generated PNG charts saved here)
 ┣ 📂 reports/
 ┃ ┗ 📜 minor_project_presentation.pptx
 ┣ 📜 README.md
 ┣ 📜 requirements.txt
 ┗ 📜 .gitignore
```

---

## ⚙️ Setup & Run

```bash
# 1. Clone the repository
git clone https://github.com/your-username/vinayak-technoplast-sales-analysis.git

# 2. Navigate to project folder
cd vinayak-technoplast-sales-analysis

# 3. Install dependencies
pip install -r requirements.txt

# 4. Option A — Run Python scripts (phase by phase)
python scripts/phase1_data_cleaning.py   # always run this first!
python scripts/phase2_eda.py
python scripts/phase3_customer_analysis.py
python scripts/phase4_product_analysis.py
python scripts/phase5_time_analysis.py
python scripts/phase6_insights.py

# 4. Option B — Open Jupyter Notebooks
jupyter notebook
```

> ⚠️ **Always run Phase 1 first.** All other phases depend on `output/clean_data.csv` which is generated by Phase 1.

### requirements.txt

```
pandas
numpy
matplotlib
seaborn
openpyxl
jupyter
```

### .gitignore (important — data privacy)

```
# Raw data files — confidential, never push to GitHub
data/
*.xlsx
*.xls

# Generated output (optional to ignore)
output/
charts/

# Python cache
__pycache__/
*.pyc
.ipynb_checkpoints/
```

---

## 📈 Key Insights

- 📌 Top 2 customers contribute **~57% of total revenue** *(high dependency risk)*
- 📌 **Raw Material sales dominate** — higher revenue share vs Auto Parts
- 📌 A small subset of customers drives majority of revenue — **Pareto pattern observed**
- 📌 Sales volume shows **clear seasonal variation** across the year
- 📌 Certain product categories consistently outperform others across all months
- 📌 **Price inconsistency detected** — same products sold at different rates to different customers
- 📌 High-value transaction outliers detected and flagged using **IQR method**

---

## 🎯 Project Scope & Use Cases

This analytical framework can help businesses:

- Understand sales performance trends over time
- Identify high-demand products and peak sales periods
- Analyze customer purchasing behavior and loyalty patterns
- Detect revenue concentration risks early
- Improve inventory planning and distribution strategies

---

## 🔮 Expected Results & Impact

| Outcome | Details |
|---------|---------|
| Sales pattern insights | Monthly, quarterly, and seasonal trends identified |
| Top performers | Best customers and products ranked by revenue |
| Risk detection | Revenue concentration and pricing inconsistencies flagged |
| Scalable framework | Reusable pipeline for any future month's data |
| Decision support | Actionable recommendations for business leadership |

---

## 📝 Project Status

| Phase | Status |
|-------|--------|
| Phase 1 — Data Cleaning & Preprocessing | ✅ Completed |
| Phase 2 — Exploratory Data Analysis | ✅ Completed |
| Phase 3 — Customer Analysis | ✅ Completed |
| Phase 4 — Product Analysis | ✅ Completed |
| Phase 5 — Time Trend Analysis | ✅ Completed |
| Phase 6 — Business Insight Generation | ✅ Completed |
| Interactive Dashboard (Streamlit) | ✅ Completed |
| Final Report | ✅ Completed |

---

## 🙏 Acknowledgements

We sincerely thank **Mr. Deo Kumar Singh** *(Industry Mentor, Vinayak Technoplast)* for providing real business data and valuable domain guidance, and **Mr. Suman Kumar Das** *(Faculty Mentor, K.R. Mangalam University)* for continuous academic support throughout this project.

---

## 📬 Contact

**Mohd Aman** — Team Lead | BCA (AI & Data Science), K.R. Mangalam University
🔗 [LinkedIn](https://linkedin.com/in/your-profile) | 📧 your-email@example.com

---

<p align="center">
  <i>Submitted as Minor Project-II | BCA AI & Data Science | K.R. Mangalam University | 2025</i>
</p>
