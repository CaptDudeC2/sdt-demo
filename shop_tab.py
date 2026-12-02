"""Shop Performance tab — structured to mirror the sheet, not a raw dump.

Layout:
  - KPI band (4 cards): Total Shop Clock Hours / Total Flag Hours /
    Blended Shop Efficiency / Overtime Hours (Weekly)
  - Weekly Clocked Hours + Weekly Flagged Hours employee tables
    (blue header rows, pale-blue total rows, like the sheet)
  - Technician Production & Efficiency | Unapplied Labor Dollars
    side by side, with green/yellow efficiency cells and the dark
    navy grand-total row.
"""
import math

import pandas as pd
import streamlit as st


_BLUE = "#C9CDD4"
_SECTION = "#26262A"
_TOTAL = "#2E2E33"
_NAVY = "#2A2A2E"
_GREEN = "#26331F"
_YELLOW = "#36362E"

_BLANK = {"nan", "none"}


@st.cache_data(ttl=300)
def _load_shop():
    # Demo: bundled CSV with the same shape as the Shop Performance tab.
    return pd.read_csv("demo_data/shop_performance.csv", header=None, dtype=str)


def _v(df, r, c):
    if r >= len(df) or c >= len(df.columns):
        return ""
    x = df.iloc[r, c]
    if x is None:
        return ""
    try:
        if pd.isna(x):
            return ""
    except Exception:
        pass
    s = str(x).strip()
    return "" if s.lower() in _BLANK else s


def _banner(text):
    st.markdown(
        f"<div style='background-color:{_SECTION};padding:6px 12px;border-radius:6px;"
        f"font-weight:700;color:#EFE7D6;margin:14px 0 6px;'>{text}</div>",
        unsafe_allow_html=True,
    )


def _row_css(kinds):
    def css(row):
        k = kinds[row.name]
        n = len(row)
        if k == "header":
            return [f"font-weight:700;background-color:{_BLUE};color:#171410"] * n
        if k == "section":
            return [f"font-weight:700;background-color:{_SECTION};color:#EFE7D6"] * n
        if k == "subtotal":
            return [f"font-weight:700;background-color:{_TOTAL}"] * n
        if k == "grand":
            return [f"font-weight:700;background-color:{_NAVY};color:#EFE7D6"] * n
        return [""] * n

    return css


def _eff_css(kinds):
    """Green/yellow efficiency cells, data rows only (like the sheet)."""

    def css(col):
        out = []
        for i, val in enumerate(col):
            if kinds[i] != "data":
                out.append("")
                continue
            try:
                p = float(str(val).replace("%", "").strip())
            except (ValueError, TypeError):
                out.append("")
                continue
            if p >= 100:
                out.append(f"background-color:{_GREEN};font-weight:700")
            elif p >= 80:
                out.append(f"background-color:{_YELLOW};font-weight:700")
            else:
                out.append("")
        return out

    return css


def _simple_table(df, header_r):
    """Employee table: blue header row, data rows, pale-blue total row."""
    ncols = sum(1 for c in range(len(df.columns)) if _v(df, header_r, c))
    if not ncols:
        return
    cols = [_v(df, header_r, c) for c in range(ncols)]
    rows, kinds = [], []
    r = header_r + 1
    while r < len(df):
        t = _v(df, r, 0)
        if t.startswith("Total"):
            rows.append([_v(df, r, c) for c in range(ncols)])
            kinds.append("subtotal")
            break
        if t:
            rows.append([_v(df, r, c) for c in range(ncols)])
            kinds.append("data")
        r += 1
    d = pd.DataFrame([cols] + rows)
    kinds = ["header"] + kinds
    sty = d.style.apply(_row_css(kinds), axis=1)
    st.dataframe(sty, hide_index=True, use_container_width=True)


def _prod_tables(df, sec_r):
    """Split rows below the production section into left/right tables."""
    left, right = [], []
    r = sec_r + 1
    while r < len(df):
        t0 = _v(df, r, 0)
        t7 = _v(df, r, 7)
        if not t0 and not t7:
            r += 1
            continue
        if t0 == "Technician":
            left.append(("header", [_v(df, r, c) for c in range(6)]))
            right.append(("header", [t0] + [_v(df, r, c) for c in (7, 8, 9)]))
        elif t0.startswith("Shop Total"):
            left.append(("grand", [_v(df, r, c) for c in range(6)]))
            right.append(("grand", [t0] + [_v(df, r, c) for c in (7, 8, 9)]))
            break
        elif "PRODUCTION" in t0:
            left.append(("section", [t0] + [""] * 5))
            right.append(("section", [t7] + [""] * 3))
        elif t0.endswith("Subtotal"):
            left.append(("subtotal", [_v(df, r, c) for c in range(6)]))
            right.append(("subtotal", [t0] + [_v(df, r, c) for c in (7, 8, 9)]))
        elif t0:
            left.append(("data", [_v(df, r, c) for c in range(6)]))
            right.append(("data", [t0] + [_v(df, r, c) for c in (7, 8, 9)]))
        r += 1
    return left, right


def _render_prod(side_rows):
    kinds = [k for k, _ in side_rows]
    d = pd.DataFrame([vals for _, vals in side_rows])
    sty = d.style.apply(_row_css(kinds), axis=1)
    if len(d.columns) > 3 and "Efficiency %" in d.iloc[0].tolist():
        sty = sty.apply(_eff_css(kinds), axis=0, subset=[3])
    st.dataframe(sty, hide_index=True, use_container_width=True)


def render_shop_tab():
    df = _load_shop()
    col0 = df.iloc[:, 0].fillna("").astype(str).str.strip()

    # KPI band across the top (sheet rows 2-3: group labels + values)
    kpis = [
        (_v(df, 1, c), _v(df, 2, c))
        for c in range(len(df.columns))
        if _v(df, 1, c)
    ]
    if kpis:
        kcols = st.columns(len(kpis))
        for (label, value), kc in zip(kpis, kcols):
            kc.metric(label.title(), value)

    # Weekly Clocked Hours / Weekly Flagged Hours employee tables
    emp = col0[col0 == "EMPLOYEE"].index.tolist()
    for h in emp:
        banner = _v(df, int(h) - 1, 0)
        if banner:
            _banner(banner)
        _simple_table(df, int(h))

    # Technician Production & Efficiency | Unapplied Labor, side by side
    sec = col0[col0.str.startswith("TECHNICIAN PRODUCTION")].index.tolist()
    if sec:
        sec_r = int(sec[0])
        left, right = _prod_tables(df, sec_r)
        c1, c2 = st.columns(2)
        with c1:
            _banner(_v(df, sec_r, 0))
            _render_prod(left)
        with c2:
            _banner(_v(df, sec_r, 7))
            _render_prod(right)
