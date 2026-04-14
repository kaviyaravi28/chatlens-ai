from app import db
from datetime import datetime
import json


class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey('cases.id'), nullable=False)
    timestamp = db.Column(db.DateTime)
    sender = db.Column(db.String(255))
    content = db.Column(db.Text, nullable=False)
    risk_level = db.Column(db.String(10), default='low')  # low, medium, high
    risk_score = db.Column(db.Float, default=0.0)
    _threat_types = db.Column('threat_types', db.Text, default='[]')
    _matched_keywords = db.Column('matched_keywords', db.Text, default='[]')
    flagged = db.Column(db.Boolean, default=False)
    message_index = db.Column(db.Integer)  # original order in file

    @property
    def threat_types(self):
        try:
            return json.loads(self._threat_types or '[]')
        except Exception:
            return []

    @threat_types.setter
    def threat_types(self, value):
        self._threat_types = json.dumps(value)

    @property
    def matched_keywords(self):
        try:
            return json.loads(self._matched_keywords or '[]')
        except Exception:
            return []

    @matched_keywords.setter
    def matched_keywords(self, value):
        self._matched_keywords = json.dumps(value)

    @property
    def risk_badge_class(self):
        if self.risk_level == 'high':
            return 'badge-high'
        elif self.risk_level == 'medium':
            return 'badge-medium'
        return 'badge-low'

    def __repr__(self):
        return f'<Message {self.id} [{self.risk_level}]>'
