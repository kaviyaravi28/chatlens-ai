from app import db
from datetime import datetime


class Case(db.Model):
    __tablename__ = 'cases'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default='pending')  # pending, analyzing, complete, failed
    risk_score = db.Column(db.Float, default=0.0)
    risk_level = db.Column(db.String(10), default='low')  # low, medium, high
    message_count = db.Column(db.Integer, default=0)
    flagged_count = db.Column(db.Integer, default=0)
    platform = db.Column(db.String(20), default='unknown')  # whatsapp, telegram, unknown
    analysis_summary = db.Column(db.Text)

    messages = db.relationship('Message', backref='case', lazy='dynamic', cascade='all, delete-orphan')
    reports = db.relationship('Report', backref='case', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def risk_color(self):
        if self.risk_level == 'high':
            return '#EF4444'
        elif self.risk_level == 'medium':
            return '#F59E0B'
        return '#10B981'

    @property
    def risk_badge_class(self):
        if self.risk_level == 'high':
            return 'badge-high'
        elif self.risk_level == 'medium':
            return 'badge-medium'
        return 'badge-low'

    def __repr__(self):
        return f'<Case {self.id} - {self.original_filename}>'
