from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func

from app import db
from app.models.case import Case
from app.models.message import Message
from app.models.report import Report

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def index():
    # Stats
    total_cases = Case.query.filter_by(user_id=current_user.id).count()
    total_reports = Report.query.join(Case).filter(Case.user_id == current_user.id).count()
    high_risk_msgs = (
        Message.query
        .join(Case)
        .filter(Case.user_id == current_user.id, Message.risk_level == 'high')
        .count()
    )
    threat_alerts = (
        Case.query
        .filter_by(user_id=current_user.id)
        .filter(Case.risk_level.in_(['high', 'medium']))
        .count()
    )

    # Recent cases for activity feed
    recent_cases = (
        Case.query
        .filter_by(user_id=current_user.id)
        .order_by(Case.upload_time.desc())
        .limit(8)
        .all()
    )

    # Threat distribution for chart
    threat_dist = (
        db.session.query(Case.risk_level, func.count(Case.id))
        .filter_by(user_id=current_user.id)
        .group_by(Case.risk_level)
        .all()
    )
    threat_data = {'high': 0, 'medium': 0, 'low': 0}
    for level, count in threat_dist:
        threat_data[level] = count

    # Recent flagged messages
    recent_messages = (
        Message.query
        .join(Case)
        .filter(Case.user_id == current_user.id, Message.flagged == True)
        .order_by(Message.id.desc())
        .limit(10)
        .all()
    )

    return render_template(
        'dashboard/index.html',
        total_cases=total_cases,
        total_reports=total_reports,
        high_risk_msgs=high_risk_msgs,
        threat_alerts=threat_alerts,
        recent_cases=recent_cases,
        threat_data=threat_data,
        recent_messages=recent_messages,
    )


@dashboard_bp.route('/api/stats')
@login_required
def api_stats():
    """JSON endpoint for chart data."""
    threat_dist = (
        db.session.query(Case.risk_level, func.count(Case.id))
        .filter_by(user_id=current_user.id)
        .group_by(Case.risk_level)
        .all()
    )
    data = {'high': 0, 'medium': 0, 'low': 0}
    for level, count in threat_dist:
        data[level] = count
    return jsonify(data)
