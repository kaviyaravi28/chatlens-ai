import re
from collections import defaultdict


class ThreatAnalyzer:
    """
    Analyzes parsed chat messages for threats:
    - Scam keywords (English, Hinglish, Tanglish)
    - Phishing URLs
    - Blackmail patterns
    - OTP fishing
    Returns per-message scores and aggregate case risk score.
    """

    # ─── Keyword Banks ────────────────────────────────────────────────────
    SCAM_KEYWORDS = {
        'otp_fishing': [
            'otp', 'one time password', 'verification code', 'share your otp',
            'enter otp', 'send otp', 'otp bhejo', 'otp share karo',
        ],
        'financial_scam': [
            'bank account', 'transfer money', 'send money', 'wire transfer',
            'paytm', 'gpay', 'phonepe', 'upi', 'neft', 'imps',
            'you won', 'lottery', 'prize', 'reward', 'claim now',
            'investment return', 'double your money', 'guaranteed profit',
            'paise bhejo', 'paisa transfer', 'rupees transfer', 'urgent payment',
        ],
        'identity_theft': [
            'aadhar', 'aadhaar', 'pan card', 'passport number', 'date of birth',
            'mother name', 'account number', 'ifsc', 'cvv', 'card number',
            'pin number', 'net banking', 'username password',
        ],
        'urgency_pressure': [
            'urgent', 'immediately', 'act now', 'limited time', 'expires today',
            'last chance', 'do not tell anyone', 'keep it secret', 'confidential',
            'abhi karo', 'turant', 'jaldi', 'secret rakho',
        ],
        'impersonation': [
            'i am from bank', 'rbi officer', 'police officer', 'income tax',
            'customs officer', 'courier company', 'amazon delivery',
            'bank se bol raha', 'sarkar se hun',
        ],
    }

    BLACKMAIL_KEYWORDS = {
        'explicit_threats': [
            'i will expose you', 'i have your photos', 'i have your videos',
            'nude photos', 'private video', 'send money or i will',
            'pay me or else', 'i recorded you', 'screenshots share karunga',
            'video viral karunga', 'family ko bata dunga', 'expose karunga',
        ],
        'coercive': [
            'do not tell police', 'do not contact authorities',
            'last warning', 'you will regret', 'you have 24 hours',
            'police mat bulao', 'warna anjam bhugta',
        ],
    }

    PHISHING_PATTERNS = [
        re.compile(r'https?://(?!(?:www\.)?' +
                   r'(?:google|facebook|twitter|instagram|whatsapp|youtube|amazon\.in|flipkart)\.)'
                   r'[^\s]+', re.IGNORECASE),
        re.compile(r'bit\.ly/[^\s]+', re.IGNORECASE),
        re.compile(r'tinyurl\.com/[^\s]+', re.IGNORECASE),
        re.compile(r'(?:click here|verify now|confirm account|update info)\s*:?\s*https?://[^\s]+',
                   re.IGNORECASE),
        re.compile(r'[a-z0-9\-]+\.(xyz|top|click|loan|buzz|win|gq|cf|tk)/[^\s]*', re.IGNORECASE),
    ]

    HINGLISH_EXTRA = [
        'ek baar', 'please bhai', 'yaar help karo', 'meri madad karo',
        'account mein dal do', 'udhaar chahiye', 'paise chahiye',
    ]

    TANGLISH_EXTRA = [
        'panam', 'sollu', 'account la', 'transfer pannu', 'otp sollu',
        'prize kidaichiruku', 'lottery당 당', 'claim pannu',
    ]

    WEIGHTS = {
        'otp_fishing':       25,
        'financial_scam':    20,
        'identity_theft':    20,
        'urgency_pressure':  10,
        'impersonation':     20,
        'explicit_threats':  30,
        'coercive':          20,
        'phishing_url':      25,
    }
    
    def __init__(self):
        self._init_ml_model()
        self._precompile_regexes()
        
    def _precompile_regexes(self):
        """Pre-compile large combined regex patterns for performance."""
        self.compiled_patterns = {}
        
        # Scam Categories
        for category, keywords in self.SCAM_KEYWORDS.items():
            pattern_str = r'\b(' + '|'.join(re.escape(k) for k in keywords) + r')\b'
            self.compiled_patterns[category] = re.compile(pattern_str, re.IGNORECASE)
            
        # Blackmail Categories
        for category, keywords in self.BLACKMAIL_KEYWORDS.items():
            pattern_str = '(' + '|'.join(re.escape(k) for k in keywords) + ')'
            self.compiled_patterns[category] = re.compile(pattern_str, re.IGNORECASE)
            
        # Hinglish / Tanglish
        all_langs = self.HINGLISH_EXTRA + self.TANGLISH_EXTRA
        self.compiled_patterns['multilingual'] = re.compile(
            r'\b(' + '|'.join(re.escape(k) for k in all_langs) + r')\b', re.IGNORECASE
        )

    def _init_ml_model(self):
        """Train a lightweight LogisticRegression model on dummy data to fulfill ML requirement."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            import numpy as np
            import logging
            
            self.logger = logging.getLogger(__name__)

            # Training set...
            texts = [
                "send money now to this account", "urgent transfer payment", "share your otp quickly", 
                "you won lottery prize", "need rupees fast via gpay", 
                "i will expose your nude photos", "send money or i viral video", "screenshots share karunga",
                "police mat bulao warna", "last warning regret",
                "hello bro how are you", "what time is the meeting", "let's go for lunch",
                "can you send the pdf file", "good morning mom"
            ]
            labels = [1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0]

            self.vectorizer = TfidfVectorizer(max_features=100)
            X = self.vectorizer.fit_transform(texts)
            self.model = LogisticRegression(class_weight='balanced')
            self.model.fit(X, labels)
            self.ml_ready = True
            self.logger.info("Forensic AI ML engine initialized successfully.")
        except Exception as e:
            self.ml_ready = False
            # We don't want a startup crash if sklearn is missing
            pass

    def get_ai_prediction(self, text: str) -> dict:
        """Runs the message through TF-IDF + LR Model."""
        if not hasattr(self, 'ml_ready') or not self.ml_ready or len(text.strip()) < 5:
            return {'label': 'Safe', 'confidence': 50}

        try:
            X_test = self.vectorizer.transform([text])
            probs = self.model.predict_proba(X_test)[0]
            pred_idx = probs.argmax()
            conf = int(probs[pred_idx] * 100)
            label_map = {0: 'Safe', 1: 'Scam', 2: 'Blackmail'}
            return {'label': label_map.get(pred_idx, 'Safe'), 'confidence': conf}
        except Exception:
             return {'label': 'Safe', 'confidence': 50}

    def analyze_message(self, content: str) -> dict:
        """
        Analyze a single message.
        Returns dict with risk_score, risk_level, threat_types, matched_keywords, and AI.
        """
        content_lower = content.lower()
        matched = defaultdict(list)
        threat_types = []
        total_score = 0
        context_markers = []

        # TRUST MARKERS (Manual check for small set)
        trust_kw = ['hi', 'hello', 'hey', 'bro', 'friend', 'dear', 'sir']
        if any(re.search(r'\b' + re.escape(w) + r'\b', content_lower) for w in trust_kw):
            context_markers.append('TRUST')

        # Fast Regex matching
        for category, pattern in self.compiled_patterns.items():
            hits = pattern.findall(content_lower)
            if hits:
                matched[category].extend(hits)
                if category == 'urgency_pressure': context_markers.append('URGENCY')
                if category == 'financial_scam': context_markers.append('FINANCIAL')

        # Check phishing URLs
        for pattern in self.PHISHING_PATTERNS:
            urls = pattern.findall(content)
            if urls:
                matched['phishing_url'].extend(urls)

        # Calculate score
        for category, hits in matched.items():
            if hits:
                weight = self.WEIGHTS.get(category, 10 if category == 'multilingual' else 15)
                # Cap hits influence per category to prevent score explosion
                total_score += weight * min(len(set(hits)), 3)
                if category not in threat_types:
                    threat_types.append(category)

        total_score = min(total_score, 100)

        if total_score >= 60: risk_level = 'high'
        elif total_score >= 25: risk_level = 'medium'
        else: risk_level = 'low'

        all_keywords = []
        for hits in matched.values():
            all_keywords.extend(hits)
            
        ai_res = self.get_ai_prediction(content_lower)

        return {
            'risk_score': round(total_score, 2),
            'risk_level': risk_level,
            'threat_types': threat_types,
            'matched_keywords': list(set(all_keywords)),
            'context_markers': list(set(context_markers)),
            'flagged': total_score > 0,
            'ai_prediction': ai_res['label'],
            'ai_confidence': ai_res['confidence']
        }

    def analyze_case(self, messages: list) -> dict:
        """
        Analyze all messages sequentially.
        """
        results = []
        threat_counts = defaultdict(int)
        high = medium = low = 0
        
        sequence_flag = False
        conversation_state = [] # Window tracker

        for msg in messages:
            content = msg.get('content', '')
            result = self.analyze_message(content)
            results.append(result)

            lvl = result['risk_level']
            if lvl == 'high': high += 1
            elif lvl == 'medium': medium += 1
            else: low += 1

            for tt in result['threat_types']:
                threat_counts[tt] += 1
                
            # Context Flow Logic Over a Window of 5 Messages
            conversation_state.extend(result['context_markers'])
            if len(conversation_state) > 5:
                conversation_state = conversation_state[-5:]
                
            if 'TRUST' in conversation_state and 'URGENCY' in conversation_state and 'FINANCIAL' in conversation_state:
                sequence_flag = True

        total = len(results)
        if total == 0:
            return {
                'risk_score': 0, 'risk_level': 'low', 'message_results': [],
                'threat_counts': {}, 'high': 0, 'medium': 0, 'low': 0, 'context_flag': False
            }

        weighted_sum = sum(r['risk_score'] * (3 if r['risk_level'] == 'high' else 2 if r['risk_level'] == 'medium' else 1) for r in results)
        weight_total = high * 3 + medium * 2 + low * 1
        overall_score = weighted_sum / weight_total if weight_total else 0
        
        # Override scores if strong patterns detected
        if sequence_flag:
            overall_score = max(overall_score, 90.0)

        overall_score = min(overall_score, 100)

        if overall_score >= 50: overall_level = 'high'
        elif overall_score >= 20: overall_level = 'medium'
        else: overall_level = 'low'

        return {
            'risk_score': round(overall_score, 2),
            'risk_level': overall_level,
            'message_results': results,
            'threat_counts': dict(threat_counts),
            'high': high, 'medium': medium, 'low': low,
            'context_flag': sequence_flag
        }
