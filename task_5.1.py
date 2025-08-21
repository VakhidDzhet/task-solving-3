from __future__ import annotations
import numpy as np
import cv2

def chess_numpy(img_size: int = 360, squares: int = 8, top_left_is_white: bool = True) -> np.ndarray:
    assert img_size % squares == 0, "Размер должен делиться на число клеток (360 % 8 == 0)."
    tile = img_size // squares

    pattern = (np.indices((squares, squares)).sum(axis=0) % 2).astype(np.uint8)
    if not top_left_is_white:
        pattern = 1 - pattern

    mask = np.kron(pattern, np.ones((tile, tile), dtype=np.uint8))

    white = np.array([255, 255, 255], dtype=np.uint8)
    black = np.array([0, 0, 0], dtype=np.uint8)
    img = np.where(mask[..., None] == 1, white, black)

    return img

if __name__ == "__main__":
    img = chess_numpy(img_size=360, squares=8, top_left_is_white=True)
    cv2.imwrite("chess_numpy.png", img)