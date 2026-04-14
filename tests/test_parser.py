import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.parser import ChatParser

parser = ChatParser()


class TestWhatsAppParser:
    def test_parses_whatsapp_12h(self):
        text = "14/03/2024, 10:02 AM - John: Hello there"
        msgs, platform = parser.parse(text)
        assert platform == 'whatsapp'
        assert len(msgs) == 1
        assert msgs[0]['sender'] == 'John'
        assert msgs[0]['content'] == 'Hello there'

    def test_parses_whatsapp_24h(self):
        text = "14/03/2024, 22:15 - Alice: Good evening"
        msgs, platform = parser.parse(text)
        assert platform == 'whatsapp'
        assert msgs[0]['sender'] == 'Alice'
        assert msgs[0]['content'] == 'Good evening'

    def test_multiline_message(self):
        text = (
            "14/03/2024, 10:00 AM - Bob: First line\n"
            "continuation here\n"
            "14/03/2024, 10:01 AM - Bob: Next message"
        )
        msgs, platform = parser.parse(text)
        assert len(msgs) == 2
        assert 'continuation' in msgs[0]['content']

    def test_multiple_messages(self):
        text = (
            "14/03/2024, 10:00 AM - Alice: Hello\n"
            "14/03/2024, 10:01 AM - Bob: Hi there\n"
            "14/03/2024, 10:02 AM - Alice: How are you?"
        )
        msgs, platform = parser.parse(text)
        assert len(msgs) == 3

    def test_empty_content_fallback(self):
        text = "This is not a chat format at all"
        msgs, platform = parser.parse(text)
        assert len(msgs) >= 1
        assert platform == 'unknown'


class TestParserTimestamps:
    def test_timestamp_parsed(self):
        text = "14/03/2024, 10:02 AM - John: Hello"
        msgs, _ = parser.parse(text)
        assert msgs[0]['timestamp'] is not None
        assert msgs[0]['timestamp'].day == 14
        assert msgs[0]['timestamp'].month == 3


class TestFallbackParser:
    def test_raw_text(self):
        text = "Line one\nLine two\nLine three"
        msgs, platform = parser.parse(text)
        assert platform == 'unknown'
        assert len(msgs) == 3
