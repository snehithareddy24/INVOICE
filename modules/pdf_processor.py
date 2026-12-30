from io import BytesIO

import fitz
from PIL import Image, UnidentifiedImageError

from modules.image_preprocessor import MAX_PIXELS
from modules.ocr_engine import read_image
from utils.config import MAX_PDF_PAGES
from utils.security import validate_upload


def extract_text(name: str, data: bytes) -> tuple[str, list[dict]]:
    suffix = validate_upload(name, data)
    if suffix != '.pdf':
        try:
            with Image.open(BytesIO(data)) as image:
                if image.format not in {'JPEG', 'PNG'}:
                    raise ValueError('Unsupported image content.')
                text, debug = read_image(image)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise ValueError('The image could not be opened. Try another file.') from exc
        if not text.strip():
            raise ValueError('No text detected. Try a sharper, well-lit image.')
        return text, [debug]
    try:
        document = fitz.open(stream=data, filetype='pdf')
    except Exception as exc:
        raise ValueError('The PDF could not be opened. Check that it is not corrupted.') from exc
    texts, diagnostics = [], []
    with document:
        if document.needs_pass:
            raise ValueError('Password-protected PDFs are not supported. Upload an unlocked copy.')
        if not 0 < len(document) <= MAX_PDF_PAGES:
            raise ValueError(f'PDF must contain 1 to {MAX_PDF_PAGES} pages.')
        for index, page in enumerate(document):
            try:
                text = page.get_text().strip()
                if len(text) >= 30:
                    debug = {'method': 'Embedded text', 'words': len(text.split())}
                else:
                    scale = min(2.5, (MAX_PIXELS / max(1, page.rect.width * page.rect.height)) ** 0.5)
                    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB)
                    image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
                    text, debug = read_image(image)
                texts.append(text)
                diagnostics.append({'page': index + 1, **debug})
            except ValueError:
                raise
            except Exception as exc:
                raise ValueError(f'Could not read PDF page {index + 1}. Try a new copy.') from exc
    combined = '\n\n'.join(texts)
    if not combined.strip():
        raise ValueError('No text detected in this PDF. Try a clearer scan.')
    return combined, diagnostics
