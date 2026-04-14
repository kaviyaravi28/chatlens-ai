import bleach
import re
import html


ALLOWED_TAGS = []  # No HTML tags allowed in user inputs
ALLOWED_ATTRIBUTES = {}


def sanitize_string(value: str, max_length: int = 255) -> str:
    """Strip HTML, remove dangerous chars, trim length."""
    if not isinstance(value, str):
        return ''
    # HTML escape first
    value = html.escape(value, quote=True)
    # Strip any remaining HTML with bleach
    value = bleach.clean(value, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRIBUTES, strip=True)
    # Remove null bytes and control characters
    value = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', value)
    # Trim to max_length
    return value[:max_length].strip()


def sanitize_filename(filename: str) -> str:
    """Return a safe filename."""
    if not filename:
        return 'upload.txt'
    # Keep only safe characters
    filename = re.sub(r'[^a-zA-Z0-9._\-]', '_', filename)
    # Prevent path traversal
    filename = filename.replace('..', '_')
    return filename[:100]
