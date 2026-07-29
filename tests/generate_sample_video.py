"""
Membuat video sintetis (frame kosong + noise) untuk testing pipeline
tanpa perlu RTSP/CCTV asli. Jalankan:
    python tests/generate_sample_video.py
"""
import os
import cv2
import numpy as np

OUT_PATH = os.path.join(os.path.dirname(__file__), "sample_video.mp4")


def generate(path=OUT_PATH, seconds=5, fps=10, size=(640, 480)):
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(path, fourcc, fps, size)
    for i in range(seconds * fps):
        frame = np.random.randint(0, 60, (size[1], size[0], 3), dtype=np.uint8)
        cv2.putText(frame, f"frame {i}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255, 255, 255), 2, cv2.LINE_AA)
        writer.write(frame)
    writer.release()
    print(f"Sample video dibuat: {path}")


if __name__ == "__main__":
    generate()
