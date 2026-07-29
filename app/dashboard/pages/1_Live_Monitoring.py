import os
import sys
import time

import streamlit as st

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

from app.core.runtime import build_runtime  # noqa: E402
from app.utils.draw_utils import draw_annotations  # noqa: E402

st.set_page_config(page_title="Live Monitoring", layout="wide")


@st.cache_resource
def get_runtime():
    return build_runtime(start_workers=True)


runtime = get_runtime()

st.title("📹 Live Monitoring")

camera_ids = list(runtime.config.cameras.keys())
selected = st.selectbox("Pilih kamera", camera_ids,
                         format_func=lambda cid: runtime.config.cameras[cid].name)

placeholder = st.empty()
info_col1, info_col2, info_col3 = st.columns(3)

entry = runtime.frame_bus.get(selected)
if entry is None:
    placeholder.info("Menunggu frame pertama dari kamera ini...")
else:
    cfg = runtime.config.cameras[selected]
    pipeline = runtime.workers[selected].pipeline
    frame = draw_annotations(entry["frame"], entry["result"], roi_manager=pipeline.roi_manager)
    placeholder.image(frame, channels="BGR", use_container_width=True)

    result = entry["result"]
    info_col1.metric("Deteksi (person)", len(result.detections))
    info_col2.metric("Track aktif", len(result.tracks))
    info_col3.metric("Risk Level", result.risk_level or "-")

st.caption(f"Profile: `{runtime.config.cameras[selected].profile}` | "
           f"Tracking: {'✅' if runtime.config.cameras[selected].tracking.enabled else '❌'} | "
           f"Behavior: {'✅' if runtime.config.cameras[selected].behavior.enabled else '❌'}")

time.sleep(0.5)
st.rerun()
