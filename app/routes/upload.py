import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user

from app import db, limiter
from app.models.case import Case
from app.models.message import Message
from app.services.parser import ChatParser
from app.services.analyzer import ThreatAnalyzer
from app.utils.validators import validate_upload
from app.utils.sanitizer import sanitize_filename, sanitize_string
import logging

logger = logging.getLogger(__name__)

upload_bp = Blueprint('upload', __name__)
parser = ChatParser()
analyzer = ThreatAnalyzer()


@upload_bp.route('/upload', methods=['GET', 'POST'])
@login_required
@limiter.limit('20 per hour')
def upload():
    if request.method == 'POST':
        if 'chatfile' not in request.files:
            flash('No file part in request.', 'error')
            return redirect(url_for('upload.upload'))

        file = request.files['chatfile']

        # Validate file
        is_valid, err_msg = validate_upload(file)
        if not is_valid:
            flash(err_msg, 'error')
            return redirect(url_for('upload.upload'))

        # Safe filename + store with UUID
        original_name = sanitize_filename(file.filename)
        stored_name = f'{uuid.uuid4().hex}_{original_name}'
        save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], stored_name)

        try:
            file.save(save_path)
        except Exception:
            flash('File could not be saved. Please try again.', 'error')
            return redirect(url_for('upload.upload'))

        # Create case record
        case = Case(
            user_id=current_user.id,
            original_filename=original_name,
            stored_filename=stored_name,
            status='analyzing',
        )
        db.session.add(case)
        db.session.flush()  # get case.id

        # Parse chat
        try:
            with open(save_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()

            if not content.strip():
                flash('The uploaded file is empty.', 'error')
                case.status = 'failed'
                db.session.commit()
                return redirect(url_for('upload.upload'))

            messages_data, platform = parser.parse(content)
            case.platform = platform
            case.message_count = len(messages_data)

            if not messages_data:
                logger.warning(f"File {original_name} yielded 0 messages.")
                flash('No valid messages could be extracted from the file. Please check the format.', 'warning')
                case.status = 'failed'
                db.session.commit()
                return redirect(url_for('upload.upload'))

            # Analyze all messages
            analysis = analyzer.analyze_case(messages_data)
            case.risk_score = analysis.get('risk_score', 0)
            case.risk_level = analysis.get('risk_level', 'low')
            case.status = 'complete'
            case.flagged_count = analysis.get('high', 0) + analysis.get('medium', 0)
            
            if analysis.get('context_flag'):
                case.analysis_summary = "SCAM PATTERN DETECTED"

            # Persist messages (Batch insert for better performance)
            try:
                for idx, (msg_data, result) in enumerate(
                        zip(messages_data, analysis.get('message_results', []))):
                    msg = Message(
                        case_id=case.id,
                        timestamp=msg_data.get('timestamp'),
                        sender=sanitize_string(msg_data.get('sender', 'Unknown')),
                        content=msg_data.get('content', ''),
                        risk_level=result.get('risk_level', 'low'),
                        risk_score=result.get('risk_score', 0),
                        flagged=result.get('flagged', False),
                        message_index=idx,
                    )
                    
                    ai_label = result.get('ai_prediction', 'Safe')
                    ai_conf = result.get('ai_confidence', 0)
                    threat_types = result.get('threat_types', [])
                    if ai_label != 'Safe':
                        threat_types.append(f"AI Prediction: {ai_label} ({ai_conf}%)")
                    
                    msg.threat_types = list(set(threat_types))
                    msg.matched_keywords = list(set(result.get('matched_keywords', [])))
                    db.session.add(msg)
                
                db.session.commit()
                logger.info(f"Successfully processed case {case.id} with {len(messages_data)} nodes.")
            except Exception as e:
                db.session.rollback()
                logger.error(f"Failed to persist messages for case {case.id}: {str(e)}")
                raise e

            flash(f'Analysis complete! Platform: {platform.title()}. Found {case.flagged_count} suspicious nodes.', 'success')
            return redirect(url_for('analysis.results', case_id=case.id))

        except Exception as e:
            db.session.rollback()
            case.status = 'failed'
            db.session.commit()
            logger.exception(f"Fatal error during chat processing for file {original_name}")
            flash('A system error occurred during analysis. Our team has been notified.', 'error')
            return redirect(url_for('upload.upload'))

    return render_template('upload/index.html')
