import cv2


def draw_annotations(frame, result, roi_manager=None):
    """
    Menggambar ROI (jika ada), bbox deteksi, dan track_id (jika ada tracking)
    di atas frame. Dipanggil oleh dashboard untuk live view.
    """
    annotated = frame.copy()

    if roi_manager is not None:
        roi_manager.draw(annotated)

    for det in result.detections:
        x1, y1, x2, y2 = det.bbox
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
        label = f"{det.cls_name} {det.conf:.2f}"
        cv2.putText(annotated, label, (x1, max(y1 - 8, 0)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)

    for track in result.tracks:
        x1, y1, x2, y2 = track.bbox
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (255, 165, 0), 2)
        cv2.putText(annotated, f"ID:{track.track_id}", (x1, max(y1 - 8, 0)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 1, cv2.LINE_AA)

    if result.risk_level:
        color = {
            "LOW": (0, 200, 0), "MEDIUM": (0, 200, 255),
            "HIGH": (0, 100, 255), "CRITICAL": (0, 0, 255),
        }.get(result.risk_level, (255, 255, 255))
        cv2.putText(annotated, f"RISK: {result.risk_level} ({result.risk_score:.0f})",
                    (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2, cv2.LINE_AA)

    return annotated
