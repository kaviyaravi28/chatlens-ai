import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.utils.sanitizer import sanitize_string, sanitize_filename
from app.utils.validators import allowed_extension


class TestSanitizer:
    def test_strips_html_tags(self):
        result = sanitize_string('<script>alert("xss")</script>Hello')
        assert '<script>' not in result
        assert 'alert' not in result.lower() or '&lt;' in result

    def test_html_escaping(self):
        result = sanitize_string('<b>bold</b>')
        assert '<b>' not in result

    def test_max_length(self):
        long = 'A' * 500
        result = sanitize_string(long, max_length=100)
        assert len(result) <= 100

    def test_null_bytes_removed(self):
        result = sanitize_string('Hello\x00World')
        assert '\x00' not in result

    def test_empty_string(self):
        assert sanitize_string('') == ''

    def test_non_string_returns_empty(self):
        assert sanitize_string(None) == ''
        assert sanitize_string(123) == ''


class TestFilenamesSanitizer:
    def test_path_traversal_blocked(self):
        result = sanitize_filename('../../../etc/passwd')
        assert '..' not in result
        assert '/' not in result

    def test_safe_filename_preserved(self):
        result = sanitize_filename('my_chat_2024.txt')
        assert 'my_chat_2024.txt' in result

    def test_special_chars_removed(self):
        result = sanitize_filename('file name; rm -rf *.txt')
        assert ';' not in result
        assert ' ' not in result

    def test_max_length(self):
        long = 'a' * 200 + '.txt'
        result = sanitize_filename(long)
        assert len(result) <= 100


class TestFileValidators:
    def test_txt_allowed(self):
        assert allowed_extension('chat.txt') is True

    def test_exe_not_allowed(self):
        assert allowed_extension('malware.exe') is False

    def test_php_not_allowed(self):
        assert allowed_extension('shell.php') is False

    def test_no_extension(self):
        assert allowed_extension('noextension') is False

    def test_double_extension(self):
        assert allowed_extension('evil.php.txt') is True  # last ext is txt

    def test_empty_filename(self):
        assert allowed_extension('') is False

    def test_hidden_file(self):
        assert allowed_extension('.txt') is False  # no name before dot
