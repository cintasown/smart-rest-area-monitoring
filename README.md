# Smart Rest Area Monitoring — Fase 1

Status: **Kamera 1-3 (area terlarang) — jalan penuh & sudah dites end-to-end.**
Kamera 4 (area parkir: tracking + behavior + risk scoring) **belum diaktifkan** —
itu Fase 3-6 di roadmap.

## Yang sudah bisa dipakai sekarang
- Deteksi person (YOLO) di 3 kamera area terlarang
- Filter ROI (area terlarang) per kamera lewat polygon di config
- Alert dengan cooldown (tidak spam tiap frame)
- Logging event ke SQLite (`data/events.db`)
- Dashboard Streamlit: grid overview, live monitoring per kamera, riwayat alert
- Modular: tracking & behavior sudah disiapkan sebagai Null Object,
  tinggal di-enable via config saat Fase 3+ selesai

## 1. Install dependency

```bash
pip install -r requirements.txt
```

> Catatan: `ultralytics` akan otomatis download bobot `yolov8n.pt` saat pertama
> kali dipakai (butuh koneksi internet sekali). Kalau mau pakai bobot custom,
> taruh file `.pt` di folder `models/` dan ubah `model:` di `config/profiles.yaml`.

## 2. Set RTSP kamera Anda

Edit `config/cameras.yaml`, ganti `rtsp_url` tiap kamera dengan URL RTSP asli, misal:

```yaml
camera_1:
  rtsp_url: "rtsp://admin:password@192.168.1.101:554/Streaming/Channels/101"
```

Kalau belum ada CCTV terpasang, Anda bisa testing dulu pakai **file video**
(isi `rtsp_url` dengan path video, mis. `"tests/sample_video.mp4"`) atau
**webcam laptop** (isi dengan `"0"`).

Default `roi.polygon` sudah dikosongkan (`[]`) untuk Kamera 1-3, artinya
**seluruh layar** dianggap area terlarang — begitu ada person terlihat di
mana pun dalam frame, langsung dianggap pelanggaran dan dikirim alert.
Tidak perlu setting koordinat apapun. Kalau nanti Anda ingin membatasi hanya
sebagian layar saja (misal cuma area tertentu, bukan seluruh frame), tinggal
isi `polygon` dengan koordinat titik-titik area tersebut.

## 3. Jalankan dashboard

```bash
streamlit run app/dashboard/Home.py
```

Buka browser ke URL yang ditampilkan (biasanya `http://localhost:8501`).
Halaman **Live Monitoring** (sidebar) untuk fokus 1 kamera,
halaman **Alerts** untuk riwayat event dari database.

## 4. (Opsional) Jalankan mode headless tanpa dashboard

```bash
python -m app.main
```

Berguna untuk deployment server yang hanya butuh logging/alert tanpa UI.

## 5. Test tanpa RTSP / tanpa YOLO (verifikasi arsitektur)

Ada test end-to-end yang memakai `MockDetector` (bukan YOLO asli) dan video
sintetis, untuk memverifikasi seluruh alur (config → pipeline → worker →
event bus → database) benar-benar terhubung:

```bash
python tests/test_pipeline_e2e.py
```

Test ini sudah saya jalankan saat membuat project ini dan **lulus semua** —
lihat lampiran hasil run di bawah jika perlu.

## Struktur folder

```
app/
├── main.py                 # entry point headless
├── core/                   # config loader, pipeline, factory, worker, event/frame bus
├── modules/
│   ├── detection/          # YoloDetector (asli) + MockDetector (testing)
│   ├── tracking/           # NullTracker (aktif) + ByteTrack/BotSort (stub, Fase 3)
│   ├── behavior/           # NullBehaviorEngine (aktif) + BehaviorEngine (stub, Fase 4-5)
│   ├── risk/                # RiskScorer (siap, dipakai mulai Fase 6)
│   └── zones/               # RoiManager (aktif, dipakai Fase 1)
├── storage/                 # EventRepository (SQLite)
├── alerts/                  # AlertManager + ConsoleNotifier
├── dashboard/                # Streamlit app (Home + pages)
└── utils/                    # RtspReader, logger, draw_utils
config/
├── cameras.yaml              # konfigurasi kamera aktual
└── profiles.yaml             # profile modul reusable (restricted_area, parking_behavior)
tests/
├── test_pipeline_e2e.py      # test arsitektur tanpa YOLO/RTSP asli
└── generate_sample_video.py  # generator video dummy untuk testing
```

## Cara menambah kamera baru (tanpa ubah kode)

Cukup tambah entry baru di `config/cameras.yaml`:

```yaml
camera_5:
  name: "Area Terlarang - Zona D"
  rtsp_url: "rtsp://..."
  profile: restricted_area   # reuse profile yang sudah ada
  roi:
    polygon: [[..]]
  alert:
    cooldown_seconds: 10
```

Restart aplikasi — tidak perlu menyentuh satu pun file `.py`.

## Roadmap selanjutnya

| Fase | Isi |
|---|---|
| 2 | AlertManager lanjutan (Telegram/Webhook notifier), halaman Settings di dashboard |
| 3 | Implementasi `ByteTrackTracker` asli untuk Kamera 4 |
| 4 | Behavior rules dasar: loitering, vehicle_approach, vehicle_switching |
| 5 | Behavior rules lanjutan: peeking, door/window interaction, object handling (heuristik) |
| 6 | RiskScorer aktif penuh + tampilan gauge risk di dashboard |
| 7 | Hardening skalabilitas (Redis FrameBus, inference server/batching) untuk puluhan-ratusan kamera |

Lihat dokumen arsitektur lengkap (`smart-rest-area-architecture.md`, dikirim
sebelumnya) untuk detail desain tiap fase.
