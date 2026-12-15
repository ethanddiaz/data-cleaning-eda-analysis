# 📊 Data Cleaning & Exploratory Data Analysis (EDA) Portfolio

End-to-end data wrangling, statistical profiling, hypothesis testing, and visual storytelling workflows built in **Python** and **Jupyter Notebooks** across two real-world business domains.

---

## 📁 Repository Structure

```text
data-cleaning-eda-analysis/
├── data/
│   ├── raw_ecommerce_orders.csv       # Raw transactional dataset (~10,140 records)
│   ├── clean_ecommerce_orders.csv     # Standardized, imputed, analysis-ready orders
│   ├── raw_telecom_churn.csv          # Raw subscription dataset (~7,095 records)
│   └── clean_telecom_churn.csv        # Standardized dataset with engineered cohorts
├── notebooks/
│   ├── 01_ecommerce_eda.ipynb         # Case Study 1: LATAM E-Commerce Orders & Returns
│   └── 02_telecom_churn_eda.ipynb     # Case Study 2: Telecom/SaaS Customer Churn
├── src/
│   └── generate_raw_datasets.py       # Reproducible raw dataset generator
├── assets/
│   ├── ecommerce_overview.png         # Executive summary charts (Case Study 1)
│   └── churn_drivers.png              # Statistical & cohort charts (Case Study 2)
└── requirements.txt
```

---

## 🛒 Case Study 1: LATAM E-Commerce Orders & Return Drivers
📓 **Notebook:** [`notebooks/01_ecommerce_eda.ipynb`](notebooks/01_ecommerce_eda.ipynb)

![LATAM E-Commerce Overview](assets/ecommerce_overview.png)

* **Data Quality Issues Resolved:** Removed 140 exact duplicates, parsed 3 mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Mon DD, YYYY`), normalized bilingual/inconsistent category labels, corrected negative unit prices, capped `18x` data-entry outliers using category-level IQR fences, and imputed missing delivery/rating fields via group medians.
* **Key Business Findings:**
  * `Electronics` generates the highest net revenue share, with sharp Q4 seasonal peaks across all 5 Latin American markets.
  * Orders exceeding the **6-day delivery SLA** suffer roughly double the return rate across every product category.

---

## 📡 Case Study 2: Telecom / SaaS Customer Churn & Hypothesis Testing
📓 **Notebook:** [`notebooks/02_telecom_churn_eda.ipynb`](notebooks/02_telecom_churn_eda.ipynb)

![Customer Churn Drivers](assets/churn_drivers.png)

* **Data Quality Issues Resolved:** Deduplicated customer records, parsed string currency fields (`$`, commas, blank spaces) into numeric floats, standardized contract labels (`M2M`, `Monthly`, `1 Year`), and replaced `-1` sentinel values in 6-month support ticket counts.
* **Statistical Validation & Findings:**
  * **Chi-Square Test ($\chi^2$):** Confirmed a statistically significant relationship ($p < 0.001$) between contract structure and churn—`Month-to-month` subscribers churn at over **3x** the rate of annual contract holders.
  * **Mann-Whitney U Test:** Verified significant tenure differences ($p < 0.001$) between churned and retained users, pinpointing the **first 6 months** and elevated support ticket volume as primary attrition triggers.

---

## 🛠️ Tech Stack

* **Languages & Notebooks:** Python 3.11, Jupyter Notebook
* **Data Manipulation & Statistics:** Pandas, NumPy, SciPy (`scipy.stats`)
* **Visualization:** Matplotlib, Seaborn
* **Automation:** GitHub Actions (`nbconvert` automated execution)
