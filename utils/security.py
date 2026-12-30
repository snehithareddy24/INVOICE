from pathlib import PurePath

from utils.config import MAX_UPLOAD_MB


def validate_upload(name: str, data: bytes) -> str:
    suffix = PurePath(name).suffix.lower()
    if suffix not in {'.jpg', '.jpeg', '.png', '.pdf'}:
        raise ValueError('Choose a JPG, JPEG, PNG or PDF file.')
    if not data or len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f'File must be nonempty and at most {MAX_UPLOAD_MB} MB.')
    signatures = {'.jpg': b'\xff\xd8\xff', '.jpeg': b'\xff\xd8\xff',
                  '.png': b'\x89PNG\r\n\x1a\n', '.pdf': b'%PDF-'}
    if not data.startswith(signatures[suffix]):
        raise ValueError('The file content does not match its extension.')
    return suffix
