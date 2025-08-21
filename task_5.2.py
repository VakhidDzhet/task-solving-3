from __future__ import annotations
import numpy as np
import cv2

def chess_cv2(img_size: int = 360, squares: int = 8, top_left_is_white: bool = True) -> np.ndarray:
    assert img_size % squares == 0, "Размер должен делиться на число клеток."
    tile = img_size // squares
    img = np.zeros((img_size, img_size, 3), dtype=np.uint8)

    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)

    for r in range(squares):
        for c in range(squares):
            is_white = ((r + c) % 2 == 0)
            if not top_left_is_white:
                is_white = not is_white
            color = WHITE if is_white else BLACK

            x0, y0 = c * tile, r * tile
            x1, y1 = (c + 1) * tile - 1, (r + 1) * tile - 1
            cv2.rectangle(img, (x0, y0), (x1, y1), color, thickness=-1)

    return img

if __name__ == "__main__":
    img = chess_cv2(img_size=360, squares=8, top_left_is_white=True)
    cv2.imwrite("chess_cv2.png", img)