from flask import Blueprint, render_template, abort, jsonify
from flask_login import login_required, current_user

from app import db
from app.models.case import Case
from app.models.message import Message
from app.utils.decorators import verified_case_owner

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/results/<int:case_id>')
@login_required
@verified_case_owner
def results(case_id):
    case = db.session.get(Case, case_id)
    if not case:
        abort(404)

    # All messages ordered by index
    messages = (
        Message.query
        .filter_by(case_id=case_id)
        .order_by(Message.message_index)
        .all()
    )

    # Stats breakdown
    high_msgs = [m for m in messages if m.risk_level == 'high']
    medium_msgs = [m for m in messages if m.risk_level == 'medium']
    low_msgs = [m for m in messages if m.risk_level == 'low']

    # Collect all threat types across case
    all_threats = {}
    for m in messages:
        for tt in m.threat_types:
            all_threats[tt] = all_threats.get(tt, 0) + 1

    return render_template(
        'analysis/results.html',
        case=case,
        messages=messages,
        high_msgs=high_msgs,
        medium_msgs=medium_msgs,
        low_msgs=low_msgs,
        all_threats=all_threats,
    )


@analysis_bp.route('/timeline/<int:case_id>')
@login_required
@verified_case_owner
def timeline(case_id):
    case = db.session.get(Case, case_id)
    if not case:
        abort(404)

    messages = (
        Message.query
        .filter_by(case_id=case_id)
        .order_by(Message.timestamp.asc().nullslast(), Message.message_index.asc())
        .all()
    )

    return render_template('analysis/timeline.html', case=case, messages=messages)


@analysis_bp.route('/api/case/<int:case_id>/data')
@login_required
@verified_case_owner
def case_data(case_id):
    """JSON data for frontend charts."""
    case = db.session.get(Case, case_id)
    if not case:
        abort(404)

    messages = Message.query.filter_by(case_id=case_id).all()
    threat_counts = {}
    for m in messages:
        for tt in m.threat_types:
            threat_counts[tt] = threat_counts.get(tt, 0) + 1

    return jsonify({
        'case_id': case_id,
        'risk_score': case.risk_score,
        'risk_level': case.risk_level,
        'message_count': case.message_count,
        'flagged_count': case.flagged_count,
        'threat_counts': threat_counts,
        'distribution': {
            'high': sum(1 for m in messages if m.risk_level == 'high'),
            'medium': sum(1 for m in messages if m.risk_level == 'medium'),
            'low': sum(1 for m in messages if m.risk_level == 'low'),
        }
    })

@analysis_bp.route('/api/case/<int:case_id>/status', methods=['POST'])
@login_required
@verified_case_owner
def update_status(case_id):
    """Update case lifecycle status (open/investigating/closed)"""
    from flask import request
    case = db.session.get(Case, case_id)
    if not case:
        abort(404)
        
    new_status = request.json.get('status')
    if new_status in ['open', 'investigating', 'closed', 'complete']:
        case.status = new_status
        db.session.commit()
        return jsonify({'success': True, 'status': new_status})
    return jsonify({'success': False}), 400
