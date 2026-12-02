"""Service Daily Tracking — Demo (Dark Shift).

The live Service Daily Tracking executive app, running on bundled fictional
example data instead of the live Service Daily Tracking Master workbook.
Built to show prospective customers what the reporting looks like, without
touching any real shop data.

Reads bundled CSVs in demo_data/ (same table shapes as the workbook tabs:
Service Performance, Shop Performance, Labor OP Sales Goals, Export Summary)
and renders the executive dashboard: pacing/CSI header, top metric cards,
advisor leaderboard, technician + ASR side-by-side, BDC, expense controls,
plus Shop Performance, Labor OP Sales Goals, and Export Summary tabs.

READ ONLY - the demo data files are static examples.
"""

from datetime import datetime

import streamlit as st
import pandas as pd
from style_utils import style_report_table
from shop_tab import render_shop_tab
from labor_tab import render_labor_tab

st.set_page_config(
    page_title="Service Daily Tracking — Demo",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CHEVY_BLUE = "#C9CDD4"
DEEP_NAVY = "#EFE7D6"
PEACH = "#F26B3A"
PEACH_LIGHT = "#3A3A3E"
GOLD = "#C9CDD4"

MONTH_LABEL = "November 2026"  # demo snapshot month

st.markdown(
    f"""
<style>
.stApp {{
    background: linear-gradient(180deg, #131315 0%, #0C0C0E 100%);
}}
.hero {{
    background: linear-gradient(135deg, #1B1B1E 0%, #33343A 100%);
    border-radius: 18px;
    padding: 2rem 1.5rem 1.6rem;
    text-align: center;
    color: white;
    border-bottom: 6px solid {PEACH};
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    margin-bottom: 1.2rem;
}}
.hero h1 {{
    color: white !important;
    font-weight: 800;
    margin: 0.3rem 0 0.4rem;
    font-size: 1.9rem;
    letter-spacing: 0.5px;
}}
.hero p {{
    color: #B9BDC6;
    margin: 0;
    font-size: 1rem;
}}
.hero .peach {{
    font-size: 2.2rem;
    line-height: 1;
}}
.hero .gold-rule {{
    width: 64px;
    height: 3px;
    background: {GOLD};
    border-radius: 2px;
    margin: 0.8rem auto 0;
}}
.pacing-strip {{
    background: #1E1E21;
    border: 1px solid {PEACH_LIGHT};
    border-left: 5px solid {PEACH};
    border-radius: 12px;
    padding: 0.7rem 1rem;
    color: {DEEP_NAVY};
    font-size: 0.95rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
    margin-bottom: 1rem;
}}
.section-title {{
    font-size: 1.25rem;
    font-weight: 800;
    color: {DEEP_NAVY};
    border-left: 5px solid {PEACH};
    padding-left: 0.6rem;
    margin: 1.2rem 0 0.6rem;
}}
.kpi-card {{
    background: #1E1E21;
    border-radius: 14px;
    padding: 0.9rem 0.6rem;
    text-align: center;
    border-top: 4px solid {PEACH};
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
}}
.kpi-card .kpi-label {{
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    color: {GOLD};
    margin-bottom: 0.3rem;
}}
.kpi-card .kpi-value {{
    font-size: 1.35rem;
    font-weight: 800;
    color: {DEEP_NAVY};
}}
[data-testid="stDataFrame"] thead tr th {{
    background-color: {CHEVY_BLUE} !important;
    color: #171410 !important;
}}
button[data-baseweb="tab"] {{
    font-weight: 600;
}}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="hero">
  <div class="peach">📈</div>
  <h1>Service Daily Tracking — Demo</h1>
  <p>Executive Pulse &middot; {MONTH_LABEL}</p>
  <div class="gold-rule"></div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="pacing-strip">🧪 <b>Demo</b> — example data from a fictional '
    'dealership (Anytown USA Auto Group). All names, hours and RO counts are '
    'made up — nothing here is real shop data.</div>',
    unsafe_allow_html=True,
)

# Demo data: bundled CSVs in demo_data/ (same shapes as the workbook tabs)
GIDS = {
    "Service Performance": "service_performance",
    "Shop Performance": "shop_performance",
    "Labor OP Goals": "labor_op_goals",
    "Export Summary": "export_summary"
}


def kpi_card(label, value):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=300)
def load_sheet(name):
    df = pd.read_csv(f"demo_data/{name}.csv")
    return df.dropna(how="all").reset_index(drop=True)  # mirror the live export: blank rows dropped


# Top Navigation Tabs
tab_exec, tab_shop, tab_labor, tab_export = st.tabs([
    "⚡ Executive Pulse",
    "🏬 Shop Performance",
    "🎯 Labor OP Sales Goals",
    "📋 Export Summary"
])

# =========================================================
# TAB 1: EXECUTIVE PULSE
# =========================================================
with tab_exec:
    try:
        df = load_sheet(GIDS["Service Performance"])

        # Pacing & CSI Header
        working_days = str(df.iloc[0, 3])
        if working_days in ["nan", "None", ""]:
            working_days = "—"
        month_pct = str(df.iloc[0, 4])
        csi_score = str(df.iloc[0, 5])
        blended = str(df.iloc[0, 6])
        st.markdown(
            f'<div class="pacing-strip">📅 Pacing: <b>{working_days}</b> '
            f'({month_pct} elapsed) &nbsp;|&nbsp; 🎯 NPS CSI: <b>{csi_score}</b> '
            f'&nbsp;|&nbsp; 📊 Blended: <b>{blended}</b></div>',
            unsafe_allow_html=True,
        )

        # Top Executive Cards
        appts = str(df.iloc[2, 7])
        appts = appts.replace(".0", "") if appts.endswith(".0") else appts
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            kpi_card("Labor Gross Actual", str(df.iloc[2, 0]))
        with c2:
            kpi_card("Tracking Service Gross", str(df.iloc[2, 2]))
        with c3:
            kpi_card("MTD Shop Hours", str(df.iloc[2, 4]))
        with c4:
            kpi_card("Total RO Count", str(df.iloc[2, 6]))
        with c5:
            kpi_card("Appointments Today", appts)

        st.divider()

        # ---------------------------------------------------------
        # Advisor Leaderboard
        # ---------------------------------------------------------
        st.markdown('<div class="section-title">📋 Advisor Performance (MTD)</div>',
                    unsafe_allow_html=True)
        advisor_headers = [
            "Metric",
            str(df.iloc[3, 1]) if str(df.iloc[3, 1]) not in ["nan", "None"] else "David",
            str(df.iloc[3, 2]) if str(df.iloc[3, 2]) not in ["nan", "None"] else "Sarah",
            str(df.iloc[3, 3]) if str(df.iloc[3, 3]) not in ["nan", "None"] else "James",
            "Shop Total / Avg",
            "Goal",
            "% to Goal"
        ]

        advisor_rows = []
        advisor_sections = []  # (sub_header_or_None, rows) — new 10/12 for Gemini's shop sub-headers
        current_header = None
        current_rows = []
        for r in range(4, len(df)):
            metric_name = str(df.iloc[r, 0]).strip()
            if "technician performance" in metric_name.lower():
                break
            if not metric_name or metric_name in ["nan", "None"]:
                continue
            # Sub-header detection: label in col 0, empty data columns
            # (e.g. "Main Shop performance", "Express Shop performance")
            col1 = str(df.iloc[r, 1]).strip()
            if metric_name.lower().endswith("performance") and col1 in ["nan", "None", ""]:
                if current_rows or current_header is None:
                    advisor_sections.append((current_header, current_rows))
                current_header = metric_name
                current_rows = []
                continue
            current_rows.append([
                metric_name,
                str(df.iloc[r, 1]),
                str(df.iloc[r, 2]),
                str(df.iloc[r, 3]),
                str(df.iloc[r, 4]),
                str(df.iloc[r, 5]),
                str(df.iloc[r, 6])
            ])
        if current_rows or current_header is not None:
            advisor_sections.append((current_header, current_rows))

        for sec_header, sec_rows in advisor_sections:
            if sec_header:
                st.markdown(
                    f'<div class="section-title">🏪 {sec_header}</div>',
                    unsafe_allow_html=True)
            if sec_rows:
                sec_df = pd.DataFrame(sec_rows, columns=advisor_headers)
                st.dataframe(sec_df, hide_index=True, use_container_width=True)

        st.divider()

        # ---------------------------------------------------------
        # Technician & ASR Side-by-Side (Rows 22 through 27)
        # ---------------------------------------------------------
        # Find exactly where Technician Performance begins
        tech_idx = 17
        for i in range(12, len(df)):
            if "technician performance" in str(df.iloc[i, 0]).lower():
                tech_idx = i
                break

        t_col, a_col = st.columns(2)

        with t_col:
            st.markdown('<div class="section-title">🔧 Technician Performance</div>',
                        unsafe_allow_html=True)
            tech_rows = []
            # Exactly 6 metric rows: Hours Turned through ROs With Video
            for r in range(tech_idx + 1, tech_idx + 7):
                if r < len(df):
                    name = str(df.iloc[r, 0]).strip()
                    if name and name not in ["nan", "None"] and "see shop" not in name.lower():
                        tech_rows.append([
                            name,
                            str(df.iloc[r, 1]),
                            str(df.iloc[r, 2]),
                            str(df.iloc[r, 3])
                        ])
            if tech_rows:
                tech_df = pd.DataFrame(tech_rows, columns=["Metric", "Actual / MTD", "Goal", "% to Goal"])
                st.dataframe(tech_df, hide_index=True, use_container_width=True)

        with a_col:
            st.markdown('<div class="section-title">🔍 ASR Metrics</div>',
                        unsafe_allow_html=True)
            asr_rows = []
            try:
                lab = load_sheet(GIDS["Labor OP Goals"])
                lab0 = lab.iloc[:, 0].fillna("").astype(str).str.strip()
                lab5 = lab.iloc[:, 5].fillna("").astype(str).str.strip()

                def _labv(r, c):
                    try:
                        v = lab.iloc[r, c]
                    except (IndexError, KeyError):
                        return ""
                    if pd.isna(v):
                        return ""
                    s = str(v).strip()
                    return "" if s.lower() in ("nan", "none") else s

                def _money(s):
                    try:
                        return float(str(s).replace("$", "").replace(",", "").strip() or 0)
                    except (ValueError, TypeError):
                        return 0.0

                sold_units, pct_goal, goal_mo = "", "", ""
                m = lab0[lab0 == "Total additional Services Sold"].index
                if len(m):
                    r0 = int(m[0])
                    sold_units, pct_goal, goal_mo = _labv(r0, 1), _labv(r0, 3), _labv(r0, 4)

                det = []
                m2 = lab0[lab0 == "Actual Dollars Sold MTD"].index
                if len(m2):
                    r = int(m2[0]) + 1
                    while r < len(lab):
                        name = _labv(r, 0)
                        if not name or name.startswith("*"):
                            break
                        det.append((_money(_labv(r, 1)), _money(_labv(r, 2))))
                        r += 1
                tot_rev = sum(d for d, _ in det)

                goal_rev = ""
                m3 = lab5[lab5 == "Total Added $$"].index
                if len(m3):
                    goal_rev = _labv(int(m3[0]), 6)

                if sold_units:
                    tgt = f"Goal {goal_mo}/mo ({pct_goal})" if goal_mo else pct_goal
                    asr_rows.append(["Additional Services Sold", f"{sold_units} units", tgt])
                if tot_rev:
                    asr_rows.append(["Added Revenue (MTD)", f"${tot_rev:,.2f}",
                                     f"{goal_rev} at 100% goal" if goal_rev else ""])
                    try:
                        avg = tot_rev / float(str(sold_units).replace(",", "").strip())
                    except (ValueError, ZeroDivisionError):
                        avg = 0
                    if avg:
                        asr_rows.append(["Avg $ per Service", f"${avg:,.2f}", ""])
            except Exception:
                asr_rows = []

            if asr_rows:
                asr_df = pd.DataFrame(asr_rows, columns=["Metric", "MTD Actual", "Target / Context"])
                st.dataframe(asr_df, hide_index=True, use_container_width=True)
            else:
                st.caption("ASR data not found — check the Labor OP tab layout.")

        st.divider()

        # ---------------------------------------------------------
        # BDC Performance & Expense Controls
        # ---------------------------------------------------------
        bdc_col, exp_col = st.columns(2)

        with bdc_col:
            st.markdown('<div class="section-title">📞 BDC Representative (Emily)</div>',
                        unsafe_allow_html=True)
            # Find BDC section
            bdc_idx = -1
            for i in range(tech_idx + 5, len(df)):
                if "bdc" in str(df.iloc[i, 0]).lower():
                    bdc_idx = i
                    break

            if bdc_idx != -1 and bdc_idx + 1 < len(df):
                bdc_df = pd.DataFrame([{
                    "Rep": str(df.iloc[bdc_idx + 1, 0]),
                    "Appts Made": str(df.iloc[bdc_idx + 1, 1]),
                    "Appts Showed": str(df.iloc[bdc_idx + 1, 2]),
                    "Missed": str(df.iloc[bdc_idx + 1, 3]),
                    "Show Rate": str(df.iloc[bdc_idx + 1, 4]),
                    "Goal": str(df.iloc[bdc_idx + 1, 5]),
                    "% to Goal": str(df.iloc[bdc_idx + 1, 6])
                }])
                st.dataframe(bdc_df.replace(["nan", "None", "NaN"], ""), hide_index=True, use_container_width=True)

        with exp_col:
            st.markdown('<div class="section-title">🚨 Expense Controls (Gross Killers)</div>',
                        unsafe_allow_html=True)
            # Find Expense section
            exp_idx = -1
            for i in range(tech_idx + 5, len(df)):
                if "expense" in str(df.iloc[i, 0]).lower():
                    exp_idx = i
                    break

            if exp_idx != -1:
                exp_rows = []
                for r in range(exp_idx + 1, min(exp_idx + 4, len(df))):
                    item = str(df.iloc[r, 0]).strip()
                    if item and item not in ["nan", "None"]:
                        exp_rows.append([
                            item,
                            str(df.iloc[r, 1]),
                            str(df.iloc[r, 2]),
                            str(df.iloc[r, 3])
                        ])
                if exp_rows:
                    exp_df = pd.DataFrame(exp_rows, columns=["Expense Line", "Actual Expense", "Budget Limit", "% of Budget"])
                    st.dataframe(exp_df, hide_index=True, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading Service Performance: {e}")

# =========================================================
# TAB 2: SHOP PERFORMANCE
# =========================================================
with tab_shop:
    st.markdown('<div class="section-title">🏬 Shop Performance Hub</div>',
                unsafe_allow_html=True)
    if GIDS["Shop Performance"] != "":
        try:

            render_shop_tab()
        except Exception as e:
            st.error(f"Error loading Shop Performance: {e}")
    else:
        st.info("Paste the Shop Performance gid when ready.")

# =========================================================
# TAB 3 & 4: PLACEHOLDERS
# =========================================================
with tab_labor:
    st.markdown('<div class="section-title">🎯 Labor OP Sales Goals</div>',
                unsafe_allow_html=True)
    if GIDS["Labor OP Goals"]:

        render_labor_tab()
    else:
        st.info("Paste the sheet's `gid` into line 38 (`GIDS['Labor OP Goals']`) when ready.")

with tab_export:
    st.markdown('<div class="section-title">📋 Export Summary</div>',
                unsafe_allow_html=True)
    if GIDS["Export Summary"]:
        df_export = load_sheet(GIDS["Export Summary"])
        st.dataframe(df_export.dropna(how="all"), use_container_width=True)
    else:
        st.info("Paste the sheet's `gid` into line 39 (`GIDS['Export Summary']`) when ready.")
