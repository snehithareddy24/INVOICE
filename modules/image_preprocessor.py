import cv2
import numpy as np
from PIL import Image, ImageOps

MAX_PIXELS = 25_000_000


def preprocess(image: Image.Image) -> np.ndarray:
    if image.width * image.height > MAX_PIXELS:
        raise ValueError('Image resolution is too large. Resize it and retry.')
    gray = np.asarray(ImageOps.exif_transpose(image).convert('L'))
    if gray.shape[1] < 1600:
        scale = min(2.0, 1600 / gray.shape[1])
        if gray.size * scale * scale <= MAX_PIXELS:
            gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    # Estimate a small skew from near-horizontal text strokes.
    lines = cv2.HoughLinesP(255 - binary, 1, np.pi / 180, 70,
                            minLineLength=max(40, binary.shape[1] // 12), maxLineGap=15)
    angles = []
    if lines is not None:
        for x1, y1, x2, y2 in lines[:, 0]:
            angle = float(np.degrees(np.arctan2(y2 - y1, x2 - x1)))
            if abs(angle) <= 10:
                angles.append(angle)
    if angles:
        angle = float(np.median(angles))
        if abs(angle) >= 0.5:
            h, w = binary.shape
            matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
            binary = cv2.warpAffine(binary, matrix, (w, h), borderValue=255)
    return binary
