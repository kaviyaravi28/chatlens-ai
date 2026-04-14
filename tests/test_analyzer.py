import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.analyzer import ThreatAnalyzer

analyzer = ThreatAnalyzer()


class TestMessageAnalysis:
    def test_clean_message_is_low(self):
        result = analyzer.analyze_message("Hey, how are you doing today?")
        assert result['risk_level'] == 'low'
        assert result['risk_score'] == 0
        assert result['flagged'] is False

    def test_otp_message_is_high(self):
        result = analyzer.analyze_message("Please share your OTP immediately to verify your account.")
        assert result['risk_level'] in ('high', 'medium')
        assert result['risk_score'] > 0
        assert 'otp_fishing' in result['threat_types']

    def test_phishing_url_detected(self):
        result = analyzer.analyze_message("Click here to verify: http://fake-bank.xyz/login?user=test")
        assert result['flagged'] is True
        assert 'phishing_url' in result['threat_types']

    def test_blackmail_detected(self):
        result = analyzer.analyze_message("I have your private video. Pay me or I will expose you.")
        assert result['risk_level'] in ('high', 'medium')
        assert len(result['threat_types']) > 0

    def test_financial_scam_detected(self):
        result = analyzer.analyze_message("You won a lottery prize! Transfer Rs.500 to claim your reward now.")
        assert result['flagged'] is True
        assert result['risk_score'] > 0

    def test_hinglish_detection(self):
        result = analyzer.analyze_message("Bhai jaldi karo, abhi account mein paise dal do. Turant!")
        assert result['flagged'] is True

    def test_urgent_pressure(self):
        result = analyzer.analyze_message("Act now! Limited time. Do not tell anyone. Keep it secret.")
        assert result['risk_score'] > 0

    def test_score_capped_at_100(self):
        text = (
            "Share your OTP now. Transfer money via UPI. "
            "You won lottery prize. Click: http://evil.xyz/win. "
            "I will expose you. Pay me. Secret rakho. Jaldi karo. "
            "Send Aadhar PAN card net banking password. Last warning."
        )
        result = analyzer.analyze_message(text)
        assert result['risk_score'] <= 100

    def test_risk_levels_thresholds(self):
        low = analyzer.analyze_message("How are you?")
        assert low['risk_level'] == 'low'

        high = analyzer.analyze_message(
            "Send OTP now. Transfer money. I will expose you. "
            "Do not tell police. Click: http://phishing.xyz/steal"
        )
        assert high['risk_level'] in ('high', 'medium')


class TestCaseAnalysis:
    def test_case_analysis_structure(self):
        messages = [
            {'content': 'Hello, how are you?', 'sender': 'Alice', 'timestamp': None},
            {'content': 'Share your OTP immediately!', 'sender': 'Scammer', 'timestamp': None},
            {'content': 'Click http://phish.xyz to verify', 'sender': 'Scammer', 'timestamp': None},
        ]
        result = analyzer.analyze_case(messages)
        assert 'risk_score' in result
        assert 'risk_level' in result
        assert 'message_results' in result
        assert len(result['message_results']) == 3
        assert result['high'] + result['medium'] + result['low'] == 3

    def test_empty_case(self):
        result = analyzer.analyze_case([])
        assert result['risk_score'] == 0
        assert result['risk_level'] == 'low'

    def test_all_clean_is_low(self):
        messages = [
            {'content': 'Good morning!', 'sender': 'Alice', 'timestamp': None},
            {'content': 'How was your day?', 'sender': 'Bob', 'timestamp': None},
        ]
        result = analyzer.analyze_case(messages)
        assert result['risk_level'] == 'low'
        assert result['high'] == 0
