# 📦 DataCo End-to-End Supply Chain Control Tower

An interactive Streamlit dashboard that simulates the daily decision-making behind
supply chain operations management — tracking SLA delivery risk, financial leakage
exposure, and inventory demand variability (ABC-XYZ classification) across a live,
filterable transaction network.

Built as a portfolio project to demonstrate end-to-end ownership: from raw
transaction data → data cleaning & classification logic → an executive-facing
analytics dashboard with an accompanying decision-making framework.

## 🚀 Live Demo

**[supply-chain-simulation-project-e8gi4ss3quujgh2v6fqhzp.streamlit.app](https://supply-chain-simulation-project-e8gi4ss3quujgh2v6fqhzp.streamlit.app/)**

## Features

- **Live Control Tower** — filterable KPIs (late delivery risk, OTIF compliance,
  financial leakage exposure) across order status, department, shipping mode,
  region, and customer segment
- **ABC-XYZ Inventory Matrix** — Pareto revenue classification (ABC) combined with
  demand-variability classification (XYZ) based on coefficient of variation of
  weekly order quantity per product
- **Dynamic typeahead search** — instantly look up records by Order ID, Product
  Name, Customer First Name, or Order City
- **Operations Manual & Decision Guide** — a companion in-app manual documenting
  methodology, key findings, and a strategic decision-making framework tied to
  each KPI

## Tech Stack

- Python
- Streamlit
- pandas / NumPy
- SQLite

## Data Source

Built on the public [DataCo Smart Supply Chain
dataset](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
(Kaggle). This is a simulation for portfolio demonstration and does not reflect
any employer's proprietary data or systems.

## Project Structure

```
supply-chain-simulation-project/
├── dashboard/
│   └── app.py              # Streamlit dashboard (Control Tower + Operations Manual)
├── scripts/
│   └── load_data.py        # Data cleaning, lead-time calc, ABC-XYZ classification
├── data/
│   └── DataCoSupplyChainDataset.csv   # Source dataset
├── database/
│   └── inventory_engine.db            # Generated SQLite DB (built automatically at runtime)
├── .gitignore
├── README.md
└── requirements.txt
```

## Key Findings

Computed on the full DataCo transaction network (180,519 orders):

- **54.83%** of orders are flagged at risk of missing their target delivery date
- **36.16%** OTIF (on-time-in-full) compliance — well below a typical 90%+ target
- **$1,570,305.36** in financial leakage exposure from canceled/fraud-flagged orders,
  concentrated in a small number of departments and regions
- Demand variability skews heavily toward **Class Z** (91 of 118 products) —
  most products in this network have volatile, hard-to-predict week-to-week demand

## Author

**Aishwarya Srivastava**
[GitHub](https://github.com/ashwarya1412) ·
[LinkedIn](https://linkedin.com/in/aishwaryaksrivastava)