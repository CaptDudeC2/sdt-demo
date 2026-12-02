"""Labor OP Sales Goals tab — structured tables mirroring the sheet.

Layout:
  - "Additional Service Recommendations" banner + op-goals table
    (blue header, pale-blue total row, gray category rows)
  - "Actual Dollars Sold MTD" | "$$$ if 100% Goal hit" side by side,
    each with blue headers, data rows, and labeled pale-blue total rows
    (no more "None" cells where the sheet has its total labels).
"""
import pandas as pd
import streamlit as st


_BLUE = "#C9CDD4"
_SECTION = "#26262A"
_TOTAL = "#2E2E33"
_GRAY = "#232327"

_BLANK = {"nan", "none"}
_GRAY_CATS = {"Fluid Services", "Brake Pads"}


@st.cache_data(ttl=300)
def _load_labor():
    # Demo: bundled CSV with the same shape as the Labor OP Sales Goals tab.
    return pd.read_csv("demo_data/labor_op_goals.csv", header=None, dtype=str)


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
        if k == "total":
            return [f"font-weight:700;background-color:{_TOTAL}"] * n
        if k == "cat":
            return [f"font-weight:700;background-color:{_GRAY}"] * n
        return [""] * n

    return css


def _upper_table(df, header_r, stop_r):
    ncols = sum(1 for c in range(len(df.columns)) if _v(df, header_r, c))
    if not ncols:
        return
    banner = _v(df, header_r + 1, 0) or "Additional Service Recommendations"
    _banner(banner)
    cols = [_v(df, header_r, c) for c in range(ncols)]
    rows, kinds = [], []
    r = header_r + 2
    while r < stop_r:
        t = _v(df, r, 0)
        if not t:
            r += 1
            continue
        vals = [_v(df, r, c) for c in range(ncols)]
        if t.startswith("Total"):
            kinds.append("total")
        elif t in _GRAY_CATS and _v(df, r + 1, 0).startswith("-"):
            kinds.append("cat")
        else:
            kinds.append("data")
        rows.append(vals)
        r += 1
    d = pd.DataFrame([cols] + rows)
    sty = d.style.apply(_row_css(["header"] + kinds), axis=1)
    st.dataframe(sty, hide_index=True, use_container_width=True)


def _money_tables(df, m2_r):
    left_rows, left_kinds = [], []
    right_rows, right_kinds = [], []
    left_rows.append([_v(df, m2_r, c) for c in (0, 1, 2, 3)])
    left_kinds.append("header")
    right_rows.append(["", _v(df, m2_r, 5), _v(df, m2_r, 7)])
    right_kinds.append("header")
    r = m2_r + 1
    while r < len(df):
        t0 = _v(df, r, 0)
        t1 = _v(df, r, 1)
        if t1 == "Total MTD $$$":
            # Blue label row (mirrors the sheet), then the pale-blue values row.
            left_rows.append([_v(df, r, c) for c in (0, 1, 2, 3)])
            left_kinds.append("header")
            right_rows.append([_v(df, r, 5), _v(df, r, 6), _v(df, r, 7)])
            right_kinds.append("total")
            r += 1
            left_rows.append([_v(df, r, c) for c in (0, 1, 2, 3)])
            left_kinds.append("total")
            break
        if t0:
            left_rows.append([_v(df, r, c) for c in (0, 1, 2, 3)])
            left_kinds.append("data")
            right_rows.append([_v(df, r, 5), _v(df, r, 6), _v(df, r, 7)])
            right_kinds.append("data")
        r += 1
    notes = []
    for rr in range(r + 1, len(df)):
        n = _v(df, rr, 5)
        if n.startswith("*Add") and n not in notes:
            notes.append(n)
    c1, c2 = st.columns(2)
    with c1:
        d = pd.DataFrame(left_rows)
        st.dataframe(
            d.style.apply(_row_css(left_kinds), axis=1),
            hide_index=True,
            use_container_width=True,
        )
    with c2:
        d = pd.DataFrame(right_rows)
        st.dataframe(
            d.style.apply(_row_css(right_kinds), axis=1),
            hide_index=True,
            use_container_width=True,
        )
    for n in notes:
        st.caption(n)


def render_labor_tab():
    df = _load_labor()
    col0 = df.iloc[:, 0].fillna("").astype(str).str.strip()

    hdr = col0[col0 == "Anytown USA Auto Group Daily Tracking"].index.tolist()
    m2 = col0[col0 == "Actual Dollars Sold MTD"].index.tolist()
    header_r = int(hdr[0]) if hdr else 0
    stop_r = int(m2[0]) if m2 else len(df)
    _upper_table(df, header_r, stop_r)
    if m2:
        _money_tables(df, int(m2[0]))
