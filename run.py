import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models.user import User
from app.models.case import Case
from app.models.message import Message
from app.models.report import Report
from datetime import datetime

app = create_app(os.environ.get('FLASK_ENV', 'development'))


@app.context_processor
def inject_globals():
    return {'now': datetime.utcnow()}


@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Case': Case, 'Message': Message, 'Report': Report}


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print('[*] Database tables created.')

        # Create default admin if none exists
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@forensic.local',
                role='admin',
            )
            admin.set_password('Admin@1234')
            db.session.add(admin)
            db.session.commit()
            print('[*] Default admin created: admin / Admin@1234')
        else:
            print('[*] Admin user already exists.')

    print('[*] Starting ForensicAI — SOC Platform...')
    app.run(
        host='127.0.0.1',
        port=5001,
        debug=(os.environ.get('FLASK_ENV', 'development') == 'development'),
    )
