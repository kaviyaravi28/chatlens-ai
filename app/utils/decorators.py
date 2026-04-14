from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def admin_required(f):
    """Decorator: require admin role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated


def verified_case_owner(f):
    """Decorator: ensure case belongs to current user (or admin)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        from app.models.case import Case
        case_id = kwargs.get('case_id')
        if case_id:
            from app import db
            case = db.session.get(Case, case_id)
            if not case:
                abort(404)
            if case.user_id != current_user.id and not current_user.is_admin():
                abort(403)
        return f(*args, **kwargs)
    return decorated
