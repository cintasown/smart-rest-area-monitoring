"""
Jalankan dengan:
    streamlit run app/dashboard/Home.py

Dashboard ini membangun Runtime (CameraWorker + FrameBus + EventBus) SEKALI
lewat st.cache_resource, sehingga semua worker berjalan di proses Streamlit
yang sama dan tetap hidup walau halaman di-refresh / berpindah page.
"""
import os
import sys
import time

import streamlit as st

# Bootstrap: pastikan root project ada di sys.path supaya `import app...` jalan
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)  # supaya path relatif config/, data/ konsisten

from app.core.runtime import build_runtime  # noqa: E402
from app.utils.draw_utils import draw_annotations  # noqa: E402

st.set_page_config(page_title="Smart Rest Area Monitoring", layout="wide")


@st.cache_resource
def get_runtime():
    return build_runtime(
        cameras_path="config/cameras.yaml",
        profiles_path="config/profiles.yaml",
        db_path="data/events.db",
        start_workers=True,
    )


runtime = get_runtime()

st.title("🅿️ Smart Rest Area Monitoring")
st.caption("Fase 1 — Kamera 1-3 (deteksi person di area terlarang)")

cols = st.columns(len(runtime.config.cameras))

for col, (camera_id, cam_cfg) in zip(cols, runtime.config.cameras.items()):
    with col:
        st.subheader(cam_cfg.name)
        entry = runtime.frame_bus.get(camera_id)
        placeholder = st.empty()
        status = st.empty()

        if entry is None:
            placeholder.info("Menunggu frame pertama...")
        else:
            frame = draw_annotations(entry["frame"], entry["result"])
            placeholder.image(frame, channels="BGR", use_container_width=True)
            age = time.time() - entry["updated_at"]
            if age > 5:
                status.warning(f"Frame terakhir {age:.0f} detik lalu (cek koneksi RTSP)")
            else:
                n_detections = len(entry["result"].detections)
                if n_detections > 0:
                    status.error(f"⚠️ {n_detections} person terdeteksi di area terlarang!")
                else:
                    status.success("Aman - tidak ada person di area terlarang")

st.divider()
st.caption(
    "Buka halaman **Live Monitoring** di sidebar untuk melihat 1 kamera penuh, "
    "atau **Alerts** untuk riwayat event."
)

# Auto-refresh sederhana agar grid terus update
time.sleep(1)
st.rerun()
