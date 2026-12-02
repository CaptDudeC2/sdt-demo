import pandas as pd
import math
import re


# ---------- Styled sheet tables (Shop Performance / Labor OP Sales Goals) ----------
# Matches the Master report's look: bold colored category breaks, blank empties.
_STYLE_SECTION_FILL = "#26262A"  # light blue - category breaks
_STYLE_HEADER_FILL = "#C9CDD4"   # strong blue - column header rows
_STYLE_TOTAL_FILL = "#2E2E33"    # pale blue - total rows
_STYLE_CAT_FILL = "#232327"      # gray - category rows (Labor OP)

_BLANK_WORDS = {"None", "none", "NONE", "nan", "NaN", "NaT", "null", "<NA>"}
_NUM_RE = re.compile(r"^[+-]?\d+\.\d+$")
_DOT_RE = re.compile(r"^[+-]?\.\d+$")


def _clean_cell(v):
    """Blank missing-ish values; trim float noise (8.220000 -> 8.22, .2 -> 0.2)."""
    if v is None:
        return ""
    if isinstance(v, float):
        if math.isnan(v):
            return ""
        return f"{v:.4f}".rstrip("0").rstrip(".")
    if isinstance(v, str):
        s = v.strip()
        if s in _BLANK_WORDS:
            return ""
        if _DOT_RE.match(s):
            return ("-" if s.startswith("-") else "") + "0" + s.lstrip("+-")
        if _NUM_RE.match(s):
            return s.rstrip("0").rstrip(".")
        return v
    try:
        if pd.isna(v):
            return ""
    except Exception:
        pass
    return v


def style_report_table(df):
    """Render a raw sheet dump like the Google Sheet: bold colored breaks, no Nones."""
    df = df.reset_index(drop=True).copy(); df = df.dropna(axis=1, how="all")
    first = df.iloc[:, 0]
    texts = ["" if pd.isna(v) else str(v).strip() for v in first]
    rest_empty = df.iloc[:, 1:].isna().all(axis=1)

    sec_break, col_header, total_row, cat_row = set(), set(), set(), set()
    rest_na_frac = df.iloc[:, 1:].isna().mean(axis=1)
    for i, t in enumerate(texts):
        if not t or t.lower() == "none":
            continue
        low = t.lower()
        if rest_empty.iloc[i]:
            if len(t.split()) == 1:
                col_header.add(i)   # e.g. EMPLOYEE, Technician
            else:
                sec_break.add(i)    # e.g. WEEKLY CLOCKED HOURS ...
        elif low.startswith("total"):
            total_row.add(i)        # e.g. Total / Summary
        elif "mtd" in low and rest_na_frac.iloc[i] >= 0.8:
            col_header.add(i)       # e.g. Actual Dollars Sold MTD

    for i, t in enumerate(texts):
        if (t and not t.startswith("-") and i + 1 < len(texts)
                and texts[i + 1].startswith("-")
                and i not in sec_break and i not in col_header and i not in total_row):
            cat_row.add(i)

    def row_css(row):
        i = row.name
        n = len(row)
        if i in col_header:
            return [f"font-weight: bold; background-color: {_STYLE_HEADER_FILL}; color: #171410"] * n
        if i in sec_break:
            return [f"font-weight: bold; background-color: {_STYLE_SECTION_FILL}; color: #EFE7D6"] * n
        if i in total_row:
            return [f"font-weight: bold; background-color: {_STYLE_TOTAL_FILL}"] * n
        if i in cat_row:
            return [f"font-weight: bold; background-color: {_STYLE_CAT_FILL}"] * n
        return [""] * n

    return df.style.apply(row_css, axis=1).format(_clean_cell)
