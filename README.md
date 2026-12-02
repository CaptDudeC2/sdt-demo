# Service Daily Tracking — Demo (Dark Shift)

The live Service Daily Tracking executive app, running on bundled fictional
example data instead of the live Service Daily Tracking Master workbook.
Built to show prospective customers what the reporting looks like, without
touching any real shop data.

## What changed vs the live app

- Data source: `demo_data/service_performance.csv`,
  `demo_data/shop_performance.csv`, `demo_data/labor_op_goals.csv` and
  `demo_data/export_summary.csv` (same table shapes as the live workbook
  tabs) instead of the Google Sheets export. No sheet IDs, no live links
  anywhere in the code.
- The link button to the personal performance tracker app is removed.
- Title, hero and the banner under it say plainly this is a demo with
  invented data, and the snapshot month is pinned to November 2026.
  Everything else — layout, styling, math — is the live app untouched.

## The example data

Fictional dealership: **Anytown USA Auto Group**. November 2026, month-end
snapshot ("24 of 24 Days"). Advisors David, Sarah and James; BDC rep Emily;
eight invented technicians (Marcus Bell, Tyler Reed, Jordan Hayes,
Sam Ortiz, Kyle Brennan, Devon Pierce, Aaron Cole, Miguel Ramos).
Labor Gross $92,400, MTD shop hours 1,145.3, 445 total ROs, 129 ASR units
sold. No real names, hours, ROs or dollars anywhere in the files. The same
fictional cast and story as the Tech Pulse demo, so the two demos agree
with each other.

## Deploy (free — Streamlit Community Cloud)

1. Push this folder to a new public GitHub repo, e.g. `CaptDudeC2/sdt-demo`.
2. In Streamlit Community Cloud: New app → pick that repo → main file
   `streamlit_app.py` → Deploy. No secrets needed.
3. Share the `*.streamlit.app` link. Public apps are unlimited and free;
   the app sleeps after 12 hours idle and wakes on first visit (~30–60s).

## Files

- `streamlit_app.py` — the app (forked from the live Service Daily
  Tracking app, demo edits only)
- `shop_tab.py`, `labor_tab.py`, `style_utils.py` — the live app's tab
  renderers, with only the data source swapped
- `demo_data/*.csv` — the example data, one file per workbook tab
- `requirements.txt`, `.streamlit/config.toml` — app dependencies and theme
