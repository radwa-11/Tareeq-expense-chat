import io
import logging
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(f) for f in (ROOT / "src", ROOT / "data") if str(f) not in sys.path]

from database import get_all_expenses, initialize_database

st.title("Saved expenses")

try:
    initialize_database()
    table = pd.DataFrame(get_all_expenses())
    if not table.empty:
        table["amount"] = table["amount"].astype(float)  # stored as text
except Exception:
    logging.exception("Loading failed")
    st.error("Could not open the saved expenses. Tell the AI team.")
    st.stop()

if table.empty:
    st.info("Nothing saved yet.")
    st.stop()

totals = table.groupby("currency")["amount"].sum()
st.write("Total: " + ", ".join(f"**{v:,.2f} {k}**" for k, v in totals.items()))
st.dataframe(table, hide_index=True)

# Stop Excel from running typed text such as "=1+1" as a formula.
safe = table.apply(lambda col: col.map(
    lambda v: "'" + v if isinstance(v, str) and v.startswith("=") else v))
file = io.BytesIO()
safe.to_excel(file, index=False)
st.download_button("Download as Excel", file.getvalue(), "expenses.xlsx")
