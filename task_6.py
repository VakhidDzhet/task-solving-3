# overlay_checkers_on_existing.py
from __future__ import annotations
from pathlib import Path
import cv2
import numpy as np

def overlay_checkers(bgr: np.ndarray, squares: int = 8,
                     positions=None, radius_ratio: float = 0.4) -> np.ndarray:
    out = bgr.copy()
    h, w = out.shape[:2]
    side = min(h, w)
    tile = side // squares
    if positions is None:
        positions = [(2, 1, "red"), (2, 3, "red"),
                     (5, 4, "blue"), (5, 6, "blue")]
    COLORS = {"red": (0, 0, 255), "blue": (255, 0, 0)}  # BGR
    r = int(tile * radius_ratio)

    roi = out[:side, :side]
    for row, col, name in positions:
        cx = col * tile + tile // 2
        cy = row * tile + tile // 2
        cv2.circle(roi, (cx, cy), r, COLORS[name], thickness=-1, lineType=cv2.LINE_AA)
        cv2.circle(roi, (cx, cy), r, (0, 0, 0), thickness=2, lineType=cv2.LINE_AA)
    out[:side, :side] = roi
    return out

def add_caption(bgr: np.ndarray, text: str = "Хорошему игроку всегда везёт.", pad: int = 60) -> np.ndarray:
    h, w = bgr.shape[:2]
    canvas = np.full((h + pad, w, 3), 255, np.uint8)
    canvas[:h, :] = bgr
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale, th = 0.6, 1
    (tw, th_text), base = cv2.getTextSize(text, font, scale, th)
    x = max(0, (w - tw) // 2)
    y = h + (pad + th_text) // 2 - 5
    cv2.putText(canvas, text, (x, y), font, scale, (0, 0, 0), th, cv2.LINE_AA)
    return canvas

def process_one(path_in: Path) -> None:
    img = cv2.imread(str(path_in), cv2.IMREAD_COLOR)
    if img is None:
        print(f"[skip] Не найдено: {path_in}")
        return
    img = overlay_checkers(img)
    img = add_caption(img)
    out_path = path_in.with_name(path_in.stem + "_with_checkers.png")
    cv2.imwrite(str(out_path), img)
    print(f"[ok] {out_path.name}")

def main():
    for name in ["chess_numpy.png", "chess_cv2.png"]:
        process_one(Path(name))

if __name__ == "__main__":
    main()