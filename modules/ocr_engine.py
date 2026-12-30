import pytesseract
from PIL import Image

from modules.image_preprocessor import preprocess
from utils.config import TESSERACT_CMD


def read_image(image: Image.Image) -> tuple[str, dict]:
    if TESSERACT_CMD:
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    prepared = preprocess(image)
    try:
        result = pytesseract.image_to_data(prepared, config='--psm 3',
                                           output_type=pytesseract.Output.DICT, timeout=90)
    except pytesseract.TesseractNotFoundError as exc:
        raise ValueError('Tesseract was not found. Install it and set TESSERACT_CMD in .env.') from exc
    except (RuntimeError, OSError) as exc:
        raise ValueError('OCR could not finish. Try a clearer or smaller image.') from exc
    lines = {}
    confidences = []
    for i, word in enumerate(result['text']):
        if not word.strip():
            continue
        key = tuple(result[k][i] for k in ('block_num', 'par_num', 'line_num'))
        lines.setdefault(key, []).append(word)
        confidence = float(result['conf'][i])
        if confidence >= 0:
            confidences.append(confidence)
    text = '\n'.join(' '.join(words) for words in lines.values())
    return text, {'method': 'OCR', 'words': sum(map(len, lines.values())),
                  'mean_confidence': round(sum(confidences) / len(confidences), 1) if confidences else None}
