import os
import uuid
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db, limiter
from app.models.image_case import ImageCase
from app.services.image_analyzer import ImageAnalyzer
from app.utils.sanitizer import sanitize_filename

image_forensic_bp = Blueprint('image_forensic', __name__)
analyzer = ImageAnalyzer()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}

@image_forensic_bp.route('/image-forensic/upload', methods=['GET', 'POST'])
@login_required
@limiter.limit('20 per hour')
def upload():
    if request.method == 'POST':
        if 'imagefile' not in request.files:
            flash('No file part in request.', 'error')
            return redirect(url_for('image_forensic.upload'))

        file = request.files['imagefile']

        if file.filename == '':
            flash('No selected file.', 'error')
            return redirect(url_for('image_forensic.upload'))

        if file and allowed_file(file.filename):
            # Validate size explicitly, e.g., max 5MB (though flask limits generally apply)
            file.seek(0, os.SEEK_END)
            size = file.tell()
            file.seek(0)
            if size > 15 * 1024 * 1024:
                flash('File exceeds 15MB limit.', 'error')
                return redirect(url_for('image_forensic.upload'))

            # Secure storage
            original_name = sanitize_filename(file.filename)
            stored_name = f'img_{uuid.uuid4().hex}_{original_name}'
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], stored_name)

            try:
                file.save(save_path)
            except Exception as e:
                flash(f'File could not be saved: {str(e)}', 'error')
                return redirect(url_for('image_forensic.upload'))

            # Create case record
            case = ImageCase(
                user_id=current_user.id,
                original_filename=original_name,
                stored_filename=stored_name,
                status='analyzing',
            )
            db.session.add(case)
            db.session.flush()

            # Analyze image
            try:
                results = analyzer.analyze(save_path, original_name)
                
                case.risk_score = results['risk_score']
                case.risk_level = results['risk_level']
                case.metadata_json = json.dumps(results['metadata'])
                case.tampering_json = json.dumps(results['tampering'])
                case.reverse_search_json = json.dumps(results['reverse_search'])
                case.status = 'complete'

                db.session.commit()
                flash(f'Image forensic analysis complete. Risk level: {case.risk_level.title()}', 'success')
                return redirect(url_for('image_forensic.results', case_id=case.id))

            except Exception as e:
                db.session.rollback()
                # Assuming the file might not be found or db fails
                case_failure = ImageCase.query.get(case.id)
                if case_failure:
                    case_failure.status = 'failed'
                    db.session.commit()
                flash(f'Analysis failed: {str(e)}', 'error')
                return redirect(url_for('image_forensic.upload'))
        else:
            flash('Invalid file type. Only JPG and PNG are allowed.', 'error')
            return redirect(url_for('image_forensic.upload'))

    return render_template('image_forensic/upload.html')

@image_forensic_bp.route('/image-forensic/results/<int:case_id>')
@login_required
def results(case_id):
    case = ImageCase.query.get_or_404(case_id)
    
    # Ensure user owns this case, or is admin
    if case.user_id != current_user.id and current_user.role != 'admin':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard.index'))
        
    metadata = json.loads(case.metadata_json) if case.metadata_json else {}
    tampering = json.loads(case.tampering_json) if case.tampering_json else {}
    reverse_search = json.loads(case.reverse_search_json) if case.reverse_search_json else {}
    
    return render_template(
        'image_forensic/results.html',
        case=case,
        metadata=metadata,
        tampering=tampering,
        reverse_search=reverse_search
    )

@image_forensic_bp.route('/image-forensic/report/<int:case_id>')
@login_required
def download_report(case_id):
    case = ImageCase.query.get_or_404(case_id)
    
    if case.user_id != current_user.id and current_user.role != 'admin':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard.index'))
        
    from app.services.report_generator import ReportGenerator
    from flask import send_from_directory
    
    metadata = json.loads(case.metadata_json) if case.metadata_json else {}
    tampering = json.loads(case.tampering_json) if case.tampering_json else {}
    reverse_search = json.loads(case.reverse_search_json) if case.reverse_search_json else {}
    
    generator = ReportGenerator(current_app.config['REPORTS_FOLDER'])
    filename, _ = generator.generate_image_report(case, metadata, tampering, reverse_search)
    
    return send_from_directory(current_app.config['REPORTS_FOLDER'], filename, as_attachment=True)
