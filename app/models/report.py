from app import db
from datetime import datetime


class Report(db.Model):
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey('cases.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    pdf_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer, default=0)  # bytes

    def __repr__(self):
        return f'<Report {self.id} for Case {self.case_id}>'
