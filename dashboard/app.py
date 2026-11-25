import os
import sys
import sqlite3
import pandas as pd
import streamlit as st

# 1. Page Configuration
st.set_page_config(
    page_title="Enterprise Supply Chain Control Tower",
    page_icon="📦",
    layout="wide",
)

# 1b. Design System — fonts, spacing, and KPI card styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, sans-serif;
    }

    h1, h2, h3 {
        font-family: 'Sora', sans-serif;
        font-weight: 600;
        letter-spacing: -0.01em;
        color: #1A2233;
    }

    /* Consistent page rhythm — !important + both legacy and current
       Streamlit container selectors, since block-container's specificity
       varies by version and was likely losing to Streamlit's own default */
    .block-container,
    div[data-testid="stAppViewBlockContainer"] {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
        max-width: 1400px;
    }

    /* Tighter, even dividers — previous 1.6rem/1.6rem was compounding
       with each section's own spacing and adding up fast */
    hr {
        margin-top: 0.9rem !important;
        margin-bottom: 0.9rem !important;
        border-color: #E5E7EB;
    }

    /* KPI metrics as clean, aligned cards */
    div[data-testid="stMetric"] {
        background-color: #F7F8FA;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 14px 18px 12px 18px;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.82rem;
        font-weight: 500;
        color: #5B6472;
        letter-spacing: 0.01em;
        text-transform: uppercase;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Sora', sans-serif;
        font-size: 1.7rem;
        font-weight: 600;
        color: #1A2233;
    }

    /* Tighten the default gap Streamlit adds above/below every element */
    div[data-testid="stVerticalBlock"] {
        gap: 0.6rem;
    }

    /* Sidebar: tighter, evenly spaced filter groups */
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem !important;
        padding-left: 1.4rem;
        padding-right: 1.4rem;
    }
    section[data-testid="stSidebar"] h1 {
        font-size: 1.15rem;
        margin-bottom: 0.6rem;
    }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        font-size: 0.95rem;
        margin-top: 0.8rem;
        margin-bottom: 0.3rem;
        color: #5B6472;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    /* Tabs: more generous, evenly padded targets */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 18px;
        font-weight: 500;
        font-size: 0.92rem;
    }

    /* Tables & dataframes: rounded, aligned edges */
    .stDataFrame, .stTable {
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #E5E7EB;
    }

    /* Section body copy: comfortable line height for dense manual text */
    .stMarkdown p, .stMarkdown li {
        line-height: 1.65;
        color: #2D3646;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 2. Database Connection & Caching
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(ROOT_DIR, "database", "inventory_engine.db")
CSV_PATH = os.path.join(ROOT_DIR, "data", "DataCoSupplyChainDataset.csv")

# The SQLite DB is a large generated artifact (~100MB+) and isn't committed to
# the repo. If it's missing but the source CSV is present (e.g. on a fresh
# clone or a Streamlit Cloud deploy), build it automatically on first run.
if not os.path.exists(DB_PATH) and os.path.exists(CSV_PATH):
  scripts_dir = os.path.join(ROOT_DIR, "scripts")
  sys.path.append(scripts_dir)
  from load_data import process_and_classify_inventory

  with st.spinner("Building database from source data — first run only..."):
    process_and_classify_inventory(CSV_PATH, DB_PATH)


@st.cache_data
def load_data_from_sqlite(db_path: str, db_mtime: float):
  conn = sqlite3.connect(db_path)
  df = pd.read_sql("SELECT * FROM supply_chain_transactions", conn)
  conn.close()
  return df


df_transactions = (
    load_data_from_sqlite(DB_PATH, os.path.getmtime(DB_PATH))
    if os.path.exists(DB_PATH)
    else None
)

# --- SIDEBAR NAVIGATION (ISOLATION CONTROL) ---
st.sidebar.title("🧭 Navigation")
app_mode = st.sidebar.radio(
    "Go to",
    options=["📊 Live Control Tower", "📖 Operations Manual & Decision Guide"],
    index=0,
)

if df_transactions is None or df_transactions.empty:
  st.error(
      f"❌ Could not find database or table at {DB_PATH}. Please run your"
      " load_data.py script first!"
  )

elif app_mode == "📖 Operations Manual & Decision Guide":
  # --- ISOLATED VIEW: OPERATIONS MANUAL & DECISION GUIDE ---
  st.title("📖 Enterprise Supply Chain Control Tower - Operations Manual")
  st.markdown(
      "*Official user guide, system documentation, and strategic decision-making"
      " framework for senior operations management.*"
  )
  st.markdown("---")

  st.subheader("Why This Matters")
  st.markdown("""
        This project simulates the daily decision-making behind **supply chain operations management**:
        balancing service level, inventory risk, and financial exposure across a live, filterable
        transaction network. It was built to demonstrate end-to-end ownership — from raw transaction
        data to executive-ready KPIs and an actionable decision framework — the same skill set applied
        to managing fulfillment and inventory health across a large-scale operations network.
        """)

  st.subheader("Key Findings")
  kf1, kf2, kf3, kf4 = st.columns(4)
  kf1.metric("Late Delivery Risk Rate", "54.83%")
  kf2.metric("Financial Leakage Exposure", "$1,570,305.36")
  kf3.metric("Avg Actual Lead Time", "3.47 days")
  kf4.metric("OTIF Compliance", "36.16%")
  st.markdown("""
        *Insights surfaced from the full DataCo transaction network (180,519 orders):*
        * Over half of all orders (54.8%) are flagged at risk of missing their target delivery
          date — a strong signal that carrier SLAs or transit-time assumptions need re-baselining.
        * OTIF compliance sits at 36.2%, well below a typical 90%+ target, showing the scale of the
          fulfillment reliability gap this control tower is designed to surface.
        * Financial leakage ($1.57M across canceled/fraud-flagged orders) is concentrated in a small
          number of departments (Fan Shop, Apparel, Golf) and regions (Western Europe, Central America) —
          prioritizing audits there would capture the majority of recoverable exposure.
        * Demand variability (XYZ) skews heavily toward Class Z (91 of 118 products) — most products in
          this network have volatile, hard-to-predict week-to-week demand, meaning safety-stock policy
          needs to be tuned per-product rather than applied uniformly.
        """)

  st.subheader("Data & Methodology")
  st.markdown("""
        Built on a public e-commerce supply chain dataset (DataCo) to simulate realistic order,
        fulfillment, and financial risk patterns. This is a **simulation for portfolio demonstration**
        and does not reflect any employer's proprietary data or systems.
        """)

  st.subheader("ABC-XYZ Classification Methodology")
  st.markdown("""
        **ABC (revenue concentration):** Products are ranked by total revenue and classified using
        the standard Pareto cutoffs — the top ~80% of cumulative revenue is Class A, the next ~15% is
        Class B, and the remaining ~5% is Class C.

        **XYZ (demand variability):** Variability is measured using the coefficient of variation (CV)
        of each product's **weekly order quantity** — not the quantity on a single order line. Individual
        order-line quantities are small and tightly bounded (typically 1–5 units), so they carry almost
        no natural spread and would mask real volatility. Aggregating to weekly totals — and explicitly
        counting weeks with zero sales as zero-demand periods, rather than ignoring them — is what
        actually surfaces products with sparse or bursty demand, which is the pattern XYZ classification
        is meant to catch.

        | CV Range | Class | Meaning |
        |---|---|---|
        | < 0.5 | X | Stable, predictable demand |
        | 0.5 – 1.0 | Y | Moderate variability |
        | > 1.0 | Z | Volatile / intermittent demand |

        In this dataset, demand skews heavily toward Class Z (91 of 118 products) — a finding that only
        emerged after correcting the CV calculation to measure variability over time rather than within
        a single order line, and a useful reminder that classification outputs are only as good as the
        granularity of the metric feeding them.
        """)
  st.markdown("---")

  st.subheader("1. Control Tower Overview")
  st.markdown("""
        This simulation engine tracks and measures core supply chain metrics:
        * **SLA Delivery Risks:** Flags orders at risk of missing target delivery dates.
        * **Financial Leakage Exposure:** Calculates total capital trapped or lost due to canceled or fraudulent transactions.
        * **Inventory Optimization (ABC-XYZ):** Combines Pareto revenue analysis (ABC) with demand predictability/variability coefficients (XYZ) to guide stocking behavior.
        """)

  st.subheader("2. How to Operate the Control Tower")
  st.markdown("""
        * **Network Slicing Filters (Sidebar):** Use the dropdowns in the left-hand panel to narrow down your view by *Department Name*, *Shipping Mode*, *Order Region*, or *Customer Segment*.
        * **Inventory Control (Sidebar):** Filter products by specific ABC-XYZ segments to focus on high-priority or volatile stock groups.
        * **Dynamic Search & Auto-Suggest Lookup:** Use the typeahead search tool on the main analytics screen to instantly query specific data fields like *Order ID*, *Product Name*, *Customer Fname*, or *Destination City* with real-time database suggestions.
        """)

  st.subheader("3. Strategic Decision-Making Framework")
  st.markdown("Use the dashboard metrics to drive executive decisions:")

  decision_framework = pd.DataFrame([
      {
          "Metric": "SLA Late Delivery Risk",
          "Trigger": "Spike in specific shipping lanes or regions",
          "Action": "Rebalance local safety stock or renegotiate carrier SLAs",
      },
      {
          "Metric": "Financial Leakage Exposure",
          "Trigger": "Concentration of canceled/fraud transactions",
          "Action": "Audit regional suppliers; flag high-fraud categories for security review",
      },
      {
          "Metric": "ABC-XYZ: Class A Items",
          "Trigger": "High revenue, any demand variability",
          "Action": "Tight cycle counts; near-zero stockout tolerance",
      },
      {
          "Metric": "ABC-XYZ: Class Z Items",
          "Trigger": "Unpredictable/volatile demand",
          "Action": "Larger safety stock buffers or vendor-managed inventory contracts",
      },
  ])
  st.table(decision_framework)

  st.markdown("---")
  st.markdown(
      "*Built by Aishwarya Srivastava — "
      "[GitHub](https://github.com/ashwarya1412) · "
      "[LinkedIn](https://linkedin.com/in/aishwaryaksrivastava)*"
  )

else:
  # --- ISOLATED VIEW: LIVE CONTROL TOWER ANALYTICS ---
  st.title("📦 DataCo End-to-End Supply Chain Control Tower")
  st.markdown(
      "*Advanced operations control tower tracking live transactions, delivery"
      " risks, financial leakage exposure, inventory classes, and fulfillment"
      " performance.*"
  )

  # 3. Sidebar Filtering & Controls (Network-Wide Slicing Filters)
  st.sidebar.markdown("---")
  st.sidebar.header("⚙️ Network Slicing Filters")

  order_statuses = (
      df_transactions["Order Status"].unique().tolist()
      if "Order Status" in df_transactions.columns
      else []
  )
  selected_status = st.sidebar.selectbox(
      "Filter by Order Status", options=["All"] + order_statuses
  )

  departments = (
      df_transactions["Department Name"].unique().tolist()
      if "Department Name" in df_transactions.columns
      else []
  )
  selected_dept = st.sidebar.selectbox(
      "Filter by Department", options=["All"] + departments
  )

  shipping_modes = (
      df_transactions["Shipping Mode"].unique().tolist()
      if "Shipping Mode" in df_transactions.columns
      else []
  )
  selected_mode = st.sidebar.selectbox(
      "Filter by Shipping Mode", options=["All"] + shipping_modes
  )

  regions = (
      df_transactions["Order Region"].unique().tolist()
      if "Order Region" in df_transactions.columns
      else []
  )
  selected_region = st.sidebar.selectbox(
      "Filter by Order Region", options=["All"] + regions
  )

  segments = (
      df_transactions["Customer Segment"].unique().tolist()
      if "Customer Segment" in df_transactions.columns
      else []
  )
  selected_segment = st.sidebar.selectbox(
      "Filter by Customer Segment", options=["All"] + segments
  )

  risk_options = ["All", "Flagged Risk Only", "On-Time / Safe"]
  selected_risk = st.sidebar.selectbox(
      "Late Delivery Risk Filter", options=risk_options
  )

  # ABC-XYZ Inventory Control Filter
  st.sidebar.markdown("---")
  st.sidebar.header("📦 Inventory Optimization")
  abc_xyz_options = (
      ["All"] + sorted(df_transactions["ABC_XYZ"].dropna().unique().tolist())
      if "ABC_XYZ" in df_transactions.columns
      else ["All"]
  )
  selected_abc_xyz = st.sidebar.selectbox(
      "Filter by ABC-XYZ Matrix", options=abc_xyz_options
  )

  # --- DYNAMIC AUTO-SUGGEST SEARCH & LOOKUP ENGINE ---
  st.markdown("---")
  col_search_type, col_search_box = st.columns([1, 2])

  with col_search_type:
    search_category = st.selectbox(
        "🔍 Lookup Category",
        options=[
            "Order Id",
            "Product Name",
            "Customer Fname",
            "Order City",
        ],
        key="search_cat_select",
    )

  with col_search_box:
    # Dynamically fetch unique, sorted suggestions from the selected SQLite table column
    if search_category in df_transactions.columns:
      suggestions = (
          df_transactions[search_category].dropna().astype(str).unique().tolist()
      )
      suggestions = sorted(suggestions)
    else:
      suggestions = []

    # Native typeahead combobox providing real-time auto-suggestions as you type
    selected_search_value = st.selectbox(
        f"Type or select {search_category}...",
        options=["-- Clear Search / All --"] + suggestions,
        key="dynamic_suggestion_box",
    )
  st.markdown("---")

  # --- GLOBAL REACTIVE FILTERING PIPELINE ---
  df_filtered = df_transactions.copy()

  # Apply network-wide dropdown filters first
  if selected_status != "All":
    df_filtered = df_filtered[df_filtered["Order Status"] == selected_status]
  if selected_dept != "All":
    df_filtered = df_filtered[df_filtered["Department Name"] == selected_dept]
  if selected_mode != "All":
    df_filtered = df_filtered[df_filtered["Shipping Mode"] == selected_mode]
  if selected_region != "All":
    df_filtered = df_filtered[df_filtered["Order Region"] == selected_region]
  if selected_segment != "All":
    df_filtered = df_filtered[
        df_filtered["Customer Segment"] == selected_segment
    ]
  if selected_abc_xyz != "All" and "ABC_XYZ" in df_filtered.columns:
    df_filtered = df_filtered[df_filtered["ABC_XYZ"] == selected_abc_xyz]

  if (
      selected_risk == "Flagged Risk Only"
      and "Late_delivery_risk" in df_filtered.columns
  ):
    df_filtered = df_filtered[df_filtered["Late_delivery_risk"] == 1]
  elif (
      selected_risk == "On-Time / Safe"
      and "Late_delivery_risk" in df_filtered.columns
  ):
    df_filtered = df_filtered[df_filtered["Late_delivery_risk"] == 0]

  # Apply dynamic typeahead search suggestion filter
  if (
      selected_search_value
      and selected_search_value != "-- Clear Search / All --"
  ):
    if search_category in df_filtered.columns:
      df_filtered = df_filtered[
          df_filtered[search_category].astype(str) == selected_search_value
      ]

  # 4. Top Tier: Supply Chain Executive Control Tower KPIs
  st.markdown("### 📊 Operational & Financial Risk KPIs")
  kpi1, kpi2, kpi3, kpi4 = st.columns(4)

  total_orders = len(df_filtered)

  if "Late_delivery_risk" in df_filtered.columns:
    late_risk_count = df_filtered["Late_delivery_risk"].sum()
    late_risk_rate = (
        (late_risk_count / total_orders) * 100 if total_orders > 0 else 0.0
    )
  else:
    late_risk_rate = 0.0

  if "Order Status" in df_filtered.columns and "Sales" in df_filtered.columns:
    leakage_mask = df_filtered["Order Status"].astype(str).str.upper().isin([
        "CANCELED",
        "SUSPECTED_FRAUD",
    ])
    financial_leakage = df_filtered[leakage_mask]["Sales"].sum()
  else:
    financial_leakage = 0.0

  if (
      "Late_delivery_risk" in df_filtered.columns
      and "Order Status" in df_filtered.columns
  ):
    otif_count = len(
        df_filtered[
            (df_filtered["Late_delivery_risk"] == 0)
            & (
                ~df_filtered["Order Status"]
                .astype(str)
                .str.upper()
                .isin(["CANCELED", "SUSPECTED_FRAUD", "PENDING"])
            )
        ]
    )
    otif_rate = (otif_count / total_orders) * 100 if total_orders > 0 else 0.0
  else:
    otif_rate = 0.0

  OTIF_TARGET = 90.0  # target threshold used to color-code the badge below

  kpi1.metric(label="Filtered Transactions", value=f"{total_orders:,}")
  kpi2.metric(
      label="SLA Late Delivery Risk",
      value=f"{late_risk_rate:.2f}%",
      delta_color="inverse",
  )
  kpi3.metric(
      label="Estimated OTIF Compliance",
      value=f"{otif_rate:.2f}%",
      delta=(
          "Below Target"
          if otif_rate < OTIF_TARGET
          else "At/Above Target"
      ),
      delta_color=(
          "inverse" if otif_rate < OTIF_TARGET else "normal"
      ),
  )
  kpi4.metric(
      label="Financial Leakage Exposure",
      value=f"${financial_leakage:,.2f}",
      delta="Fraud / Canceled Exposure",
      delta_color="inverse",
  )

  st.caption(
      "🔎 Late delivery risk and OTIF compliance are currently trending"
      " below target — see the **Operations Manual & Decision Guide** tab"
      " for root-cause drivers and recommended actions."
  )

  st.markdown("---")

  # 5. Middle Tier: Interactive Analytics Tabs
  tab_abc, tab_trend, tab1, tab2, tab3, tab4 = st.tabs([
      "📊 ABC-XYZ Matrix Analysis",
      "📈 Delivery & OTIF Trend",
      "🚚 SLA Lead Times & Carrier Risk",
      "⚠️ Lifecycle & Financial Leakage",
      "📦 Department Revenue Performance",
      "📋 Live SQLite Records",
  ])

  with tab_abc:
    st.subheader("Inventory Segmentation Matrix (ABC-XYZ)")
    st.markdown(
        "Categorizes products by revenue value (ABC: Pareto rule) and demand"
        " predictability (XYZ: Coefficient of Variation)."
    )

    if "ABC_XYZ" in df_filtered.columns:
      col_m1, col_m2 = st.columns(2)
      with col_m1:
        st.markdown("#### Revenue Share by ABC Class")
        abc_summary = (
            df_filtered.groupby("ABC_Class")["Sales"]
            .sum()
            .reset_index(name="Total Revenue")
        )
        st.bar_chart(abc_summary.set_index("ABC_Class"))

      with col_m2:
        st.markdown("#### Demand Predictability Count (XYZ)")
        xyz_summary = (
            df_filtered.groupby("XYZ_Class")["Product Name"]
            .nunique()
            .reset_index(name="Unique SKUs")
        )
        st.bar_chart(xyz_summary.set_index("XYZ_Class"))

      st.markdown("#### Full Matrix Breakdown (SKU Count & Risk Level)")
      matrix_table = (
          df_filtered.groupby("ABC_XYZ")
          .agg(
              Unique_SKUs=("Product Name", "nunique"),
              Total_Sales=("Sales", "sum"),
              Avg_Quantity=("Order Item Quantity", "mean"),
          )
          .reset_index()
      )
      st.dataframe(matrix_table, use_container_width=True)
    else:
      st.info("ABC-XYZ classification column not detected.")

  with tab_trend:
    st.subheader("Late Delivery Risk & OTIF Compliance Trend (Monthly)")
    st.markdown(
        "Tracking fulfillment reliability over time — is performance"
        " improving, worsening, or stable across the order history?"
    )
    if (
        "order_dt" in df_filtered.columns
        and "Late_delivery_risk" in df_filtered.columns
        and "Order Status" in df_filtered.columns
    ):
      df_trend = df_filtered.copy()
      df_trend["order_dt"] = pd.to_datetime(df_trend["order_dt"], errors="coerce")
      df_trend = df_trend.dropna(subset=["order_dt"])

      if df_trend.empty:
        st.info("No valid order dates in the current filtered selection.")
      else:
        df_trend["order_month"] = df_trend["order_dt"].dt.to_period("M").astype(str)

        def _monthly_kpis(group):
          n = len(group)
          late_risk_pct = (group["Late_delivery_risk"].sum() / n) * 100 if n else 0.0
          otif_n = len(
              group[
                  (group["Late_delivery_risk"] == 0)
                  & (
                      ~group["Order Status"]
                      .astype(str)
                      .str.upper()
                      .isin(["CANCELED", "SUSPECTED_FRAUD", "PENDING"])
                  )
              ]
          )
          otif_pct = (otif_n / n) * 100 if n else 0.0
          return pd.Series({
              "Late Delivery Risk %": late_risk_pct,
              "OTIF %": otif_pct,
          })

        monthly = (
            df_trend.groupby("order_month")
            .apply(_monthly_kpis)
            .reset_index()
            .sort_values("order_month")
        )
        st.line_chart(monthly.set_index("order_month")[["Late Delivery Risk %", "OTIF %"]])
    else:
      st.info("Order date column not available for trend analysis.")

  with tab1:
    st.subheader("Actual Lead Time Distribution (Days)")
    st.markdown(
        "Evaluating carrier fulfillment speed and transit time duration from"
        " order placement."
    )
    if "actual_lead_time_days" in df_filtered.columns:
      df_clean_lt = df_filtered[df_filtered["actual_lead_time_days"] >= 0]
      lead_time_counts = (
          df_clean_lt["actual_lead_time_days"].value_counts().sort_index()
      )
      st.bar_chart(lead_time_counts)
    else:
      st.info("Lead time column not available.")

  with tab2:
    st.subheader("Order Status Lifecycle Breakdown")
    st.markdown(
        "Monitoring operational bottlenecks across complete, pending,"
        " processing, and exception states."
    )
    if "Order Status" in df_filtered.columns:
      status_counts = df_filtered["Order Status"].value_counts()
      st.bar_chart(status_counts)
    else:
      st.warning("Order Status column not found.")

  with tab3:
    st.subheader("Revenue & Financial Leakage by Department")
    st.markdown(
        "Assessing gross revenue generation vs. operational risk exposure per"
        " department."
    )
    if (
        "Department Name" in df_filtered.columns
        and "Sales" in df_filtered.columns
    ):
      dept_sales = (
          df_filtered.groupby("Department Name")["Sales"]
          .sum()
          .sort_values(ascending=False)
      )
      st.bar_chart(dept_sales)
    else:
      st.info("Department or Sales columns not found.")

  with tab4:
    st.subheader("Live SQLite Database Inspector")
    st.markdown(
        "Real-time data inspection for the active network slice or transaction"
        " lookup."
    )
    st.dataframe(df_filtered.head(100), use_container_width=True)

  # 6. Footer
  st.markdown("---")
  st.markdown(
      "*Enterprise Supply Chain Simulation Control Tower Built with Python,"
      " SQLite, & Streamlit*"
  )
  st.markdown(
      "*Built by Aishwarya Srivastava — "
      "[GitHub](https://github.com/ashwarya1412) · "
      "[LinkedIn](https://linkedin.com/in/aishwaryaksrivastava)*"
  )