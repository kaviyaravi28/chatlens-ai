from app import db
from datetime import datetime

class ImageCase(db.Model):
    __tablename__ = 'image_cases'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default='pending')  # pending, analyzing, complete, failed
    
    risk_score = db.Column(db.Float, default=0.0)
    risk_level = db.Column(db.String(10), default='low')  # low, medium, high
    
    # Store JSON representation of findings
    metadata_json = db.Column(db.Text, nullable=True)
    tampering_json = db.Column(db.Text, nullable=True)
    reverse_search_json = db.Column(db.Text, nullable=True)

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
        return f'<ImageCase {self.id} - {self.original_filename}>'
