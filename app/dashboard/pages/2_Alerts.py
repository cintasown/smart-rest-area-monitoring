import os
import sys
from datetime import datetime

import streamlit as st

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

from app.core.runtime import build_runtime  # noqa: E402

st.set_page_config(page_title="Alerts", layout="wide")


@st.cache_resource
def get_runtime():
    return build_runtime(start_workers=True)


runtime = get_runtime()

st.title("🚨 Riwayat Alert")

camera_ids = ["Semua kamera"] + list(runtime.config.cameras.keys())
selected = st.selectbox("Filter kamera", camera_ids)
limit = st.slider("Jumlah data", 10, 500, 100)

camera_filter = None if selected == "Semua kamera" else selected
events = runtime.repository.query_recent(camera_id=camera_filter, limit=limit)

if not events:
    st.info("Belum ada event tercatat.")
else:
    rows = []
    for e in events:
        rows.append({
            "Waktu": datetime.fromtimestamp(e["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"),
            "Kamera": e["camera_id"],
            "Tipe": e["event_type"],
            "Risk Level": e["risk_level"] or "-",
            "Risk Score": e["risk_score"] if e["risk_score"] is not None else "-",
        })
    st.dataframe(rows, use_container_width=True)

if st.button("🔄 Refresh"):
    st.rerun()
