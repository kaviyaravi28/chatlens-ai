import os
import magic


ALLOWED_EXTENSIONS = {'txt'}
ALLOWED_MIMES = {'text/plain'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def allowed_extension(filename: str) -> bool:
    """Check file extension."""
    if not filename or '.' not in filename:
        return False
    parts = filename.rsplit('.', 1)
    # Reject hidden files with no base name (e.g. '.txt')
    if not parts[0]:
        return False
    ext = parts[1].lower()
    return ext in ALLOWED_EXTENSIONS


def validate_mime_type(file_stream) -> bool:
    """Validate actual MIME type using python-magic (reads file bytes)."""
    try:
        header = file_stream.read(2048)
        file_stream.seek(0)
        mime = magic.from_buffer(header, mime=True)
        return mime in ALLOWED_MIMES
    except Exception:
        return False


def validate_file_size(file_stream) -> bool:
    """Check file is within size limit."""
    try:
        file_stream.seek(0, 2)  # seek to end
        size = file_stream.tell()
        file_stream.seek(0)
        return size <= MAX_FILE_SIZE
    except Exception:
        return False


def validate_upload(file) -> tuple:
    """
    Full validation pipeline.
    Returns (is_valid: bool, error_message: str)
    """
    if not file or not file.filename:
        return False, 'No file selected.'

    if not allowed_extension(file.filename):
        return False, 'Only .txt files are allowed.'

    if not validate_file_size(file.stream):
        return False, 'File exceeds the 5 MB size limit.'

    if not validate_mime_type(file.stream):
        return False, 'File MIME type validation failed. Ensure it is a plain text file.'

    return True, ''
