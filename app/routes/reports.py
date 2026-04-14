import os
from flask import Blueprint, render_template, abort, redirect, url_for, flash, send_from_directory, current_app
from flask_login import login_required, current_user

from app import db
from app.models.case import Case
from app.models.message import Message
from app.models.report import Report
from app.services.report_generator import ReportGenerator
from app.utils.decorators import verified_case_owner

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/reports')
@login_required
def list_reports():
    reports = (
        Report.query
        .join(Case)
        .filter(Case.user_id == current_user.id)
        .order_by(Report.created_at.desc())
        .all()
    )
    return render_template('reports/index.html', reports=reports)


@reports_bp.route('/reports/generate/<int:case_id>', methods=['POST'])
@login_required
@verified_case_owner
def generate(case_id):
    case = db.session.get(Case, case_id)
    if not case:
        abort(404)
    if case.status != 'complete':
        flash('Analysis must be complete before generating a report.', 'warning')
        return redirect(url_for('analysis.results', case_id=case_id))

    messages = (
        Message.query
        .filter_by(case_id=case_id)
        .order_by(Message.message_index)
        .all()
    )

    try:
        gen = ReportGenerator(current_app.config['REPORTS_FOLDER'])
        filename, file_size = gen.generate(case, messages)

        report = Report(case_id=case_id, pdf_filename=filename, file_size=file_size)
        db.session.add(report)
        db.session.commit()

        flash('PDF report generated successfully!', 'success')
        return redirect(url_for('reports.list_reports'))
    except Exception as e:
        flash(f'Report generation failed: {str(e)[:100]}', 'error')
        return redirect(url_for('analysis.results', case_id=case_id))


@reports_bp.route('/reports/download/<int:report_id>')
@login_required
def download(report_id):
    report = db.session.get(Report, report_id)
    if not report:
        abort(404)

    # Verify ownership
    case = db.session.get(Case, report.case_id)
    if case.user_id != current_user.id and not current_user.is_admin():
        abort(403)

    reports_folder = current_app.config['REPORTS_FOLDER']
    if not os.path.exists(os.path.join(reports_folder, report.pdf_filename)):
        abort(404)

    return send_from_directory(
        reports_folder,
        report.pdf_filename,
        as_attachment=True,
        download_name=f'forensic_report_case_{report.case_id}.pdf'
    )
