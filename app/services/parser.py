import re
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ChatParser:
    """
    Parses WhatsApp and Telegram exported chat .txt files.
    Returns a list of dicts: {timestamp, sender, content}
    """

    # WhatsApp: "12/31/2023, 10:30 AM - John: Hello"
    # WhatsApp 24h: "31/12/2023, 22:30 - John: Hello"
    WHATSAPP_PATTERNS = [
        re.compile(
            r'^\[?(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}),?\s+'
            r'(\d{1,2}:\d{2}(?::\d{2})?(?:\s?[AP]M)?)\]?\s*[-–]\s+'
            r'([^:]+):\s+(.*)',
            re.IGNORECASE
        ),
        re.compile(
            r'^(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})\s+'
            r'(\d{1,2}:\d{2}(?::\d{2})?(?:\s?[AP]M)?)\s+-\s+'
            r'([^:]+):\s+(.*)',
            re.IGNORECASE
        ),
    ]

    # Telegram: "John Doe, [31.12.2023 22:30]\nMessage text"
    # Telegram exported: "Name\nHH:MM\nMessage"
    TELEGRAM_PATTERNS = [
        re.compile(
            r'^([^,\n]+),\s+\[(\d{1,2}\.\d{1,2}\.\d{4}\s+\d{1,2}:\d{2})\]\n(.*)',
            re.MULTILINE | re.DOTALL
        ),
    ]

    DATETIME_FORMATS = [
        # With comma (original format as-is)
        '%d/%m/%Y, %I:%M %p',
        '%d/%m/%Y, %H:%M',
        '%m/%d/%Y, %I:%M %p',
        '%m/%d/%Y, %H:%M',
        '%d/%m/%y, %I:%M %p',
        '%d/%m/%y, %H:%M',
        # Without comma (how we join date + time after regex split)
        '%d/%m/%Y %I:%M %p',
        '%d/%m/%Y %H:%M',
        '%m/%d/%Y %I:%M %p',
        '%m/%d/%Y %H:%M',
        '%d/%m/%y %I:%M %p',
        '%d/%m/%y %H:%M',
        '%d/%m/%Y %H:%M',
        '%d.%m.%Y %H:%M',
        '%Y-%m-%d %H:%M:%S',
    ]

    def parse(self, content: str) -> tuple:
        """
        Parse chat content. Returns (messages, platform).
        messages: list of dicts {timestamp, sender, content}
        platform: 'whatsapp' | 'telegram' | 'unknown'
        """
        content = content.strip()
        lines = content.splitlines()
        logger.info(f"Starting parse of {len(lines)} lines")

        messages, platform = self._try_whatsapp(lines)
        if messages:
            logger.info(f"Successfully parsed as WhatsApp: {len(messages)} messages")
            return messages, 'whatsapp'

        messages, platform = self._try_telegram(content)
        if messages:
            logger.info(f"Successfully parsed as Telegram: {len(messages)} messages")
            return messages, 'telegram'

        logger.warning("Unknown format detected, falling back to raw line parsing")
        # Fallback: treat each non-empty line as a raw message
        messages = self._fallback_parse(lines)
        return messages, 'unknown'

    def _try_whatsapp(self, lines):
        messages = []
        current = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            matched = False
            for pattern in self.WHATSAPP_PATTERNS:
                m = pattern.match(line)
                if m:
                    if current:
                        messages.append(current)
                    groups = m.groups()
                    date_str, time_str, sender, content = groups[0], groups[1], groups[2], groups[3]
                    ts = self._parse_datetime(f'{date_str} {time_str}'.strip())
                    current = {
                        'timestamp': ts,
                        'sender': sender.strip(),
                        'content': content.strip()
                    }
                    matched = True
                    break

            if not matched and current:
                # Continuation of previous message
                current['content'] += '\n' + line

        if current:
            messages.append(current)

        return messages, 'whatsapp' if messages else ([], None)

    def _try_telegram(self, content):
        messages = []
        lines = content.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
                
            # Improved Telegram heuristic: Sender Name followed by [DD.MM.YY HH:MM] or just HH:MM
            # Variation 1: Name, [01.01.24 10:00]
            tg_date_match = re.match(r'^([^,\n]+),\s+\[(\d{1,2}\.\d{1,2}\.\d{2,4}\s+\d{1,2}:\d{2})\]$', line)
            
            # Variation 2: Pure Desktop Export format: Name \n HH:MM
            if not tg_date_match and i + 1 < len(lines) and re.match(r'^\d{1,2}:\d{2}$', lines[i+1].strip()):
                if len(line) < 50 and not any(c in line for c in ':/@'): # Likely a name, not a message
                    sender = line
                    timestamp_str = lines[i+1].strip()
                    msg_lines = []
                    j = i + 2
                    while j < len(lines):
                        next_line = lines[j].strip()
                        # Stop if we hit a new message signature
                        if j + 1 < len(lines) and re.match(r'^\d{1,2}:\d{2}$', lines[j+1].strip()):
                            break
                        if next_line:
                            msg_lines.append(next_line)
                        j += 1
                    
                    if msg_lines:
                        messages.append({
                            'timestamp': self._parse_datetime(timestamp_str),
                            'sender': sender,
                            'content': '\n'.join(msg_lines)
                        })
                    i = j
                    continue

            if tg_date_match:
                sender = tg_date_match.group(1)
                timestamp_str = tg_date_match.group(2)
                msg_lines = []
                j = i + 1
                while j < len(lines):
                    next_line = lines[j].strip()
                    if re.match(r'^([^,\n]+),\s+\[(\d{1,2}\.\d{1,2}\.\d{2,4}\s+\d{1,2}:\d{2})\]$', next_line):
                        break
                    if next_line:
                        msg_lines.append(next_line)
                    j += 1
                messages.append({
                    'timestamp': self._parse_datetime(timestamp_str),
                    'sender': sender,
                    'content': '\n'.join(msg_lines)
                })
                i = j
                continue
            
            i += 1

        return messages, 'telegram' if messages else ([], None)

    def _fallback_parse(self, lines):
        messages = []
        for i, line in enumerate(lines):
            line = line.strip()
            if line:
                messages.append({
                    'timestamp': None,
                    'sender': 'Unknown',
                    'content': line
                })
        return messages

    def _parse_datetime(self, dt_str):
        dt_str = dt_str.strip()
        for fmt in self.DATETIME_FORMATS:
            try:
                return datetime.strptime(dt_str, fmt)
            except ValueError:
                continue
        return None
