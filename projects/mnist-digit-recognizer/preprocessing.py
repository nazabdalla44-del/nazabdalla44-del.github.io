from PIL import Image
import numpy as np
from scipy import ndimage


def prepare_drawing(path):
    img = Image.open(path).convert('L')
    arr = np.array(img).astype('float32')

    if arr.mean() > 127:
        arr = 255 - arr

    ink = np.argwhere(arr > 30)
    if ink.size == 0:
        return np.zeros((1, 28, 28), dtype='float32')
    (y0, x0), (y1, x1) = ink.min(axis=0), ink.max(axis=0) + 1
    arr = arr[y0:y1, x0:x1]

    h, w = arr.shape
    scale = 20.0 / max(h, w)
    new_h, new_w = max(1, int(round(h * scale))), max(1, int(round(w * scale)))
    small = Image.fromarray(arr.astype('uint8')).resize((new_w, new_h), Image.LANCZOS)
    square = np.zeros((28, 28), dtype='float32')
    top, left = (28 - new_h) // 2, (28 - new_w) // 2
    square[top:top + new_h, left:left + new_w] = np.array(small, dtype='float32')

    cy, cx = ndimage.center_of_mass(square)
    square = ndimage.shift(square, (14 - cy, 14 - cx), mode='constant', cval=0.0)

    square = square / 255.0
    return square.reshape(1, 28, 28)
