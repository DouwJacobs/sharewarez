"""Disposable settings fixture. Run with an empty *_settings_workspace_test DB.

TEST_DATABASE_URL=postgresql://.../gamelibrary_settings_workspace_test \
python -m tests.settings_workspace_preview
Session: http://localhost:5019/_preview/session?role=admin&theme=default
No worker runs. No provider credentials or real accounts are imported.
"""
import os

from sqlalchemy.engine import make_url

url = os.environ['TEST_DATABASE_URL']
if not (make_url(url).database or '').endswith('_settings_workspace_test'):
    raise RuntimeError('An isolated settings workspace test database is required')
os.environ.update(DATABASE_URL=url, PYTEST_CURRENT_TEST='settings-workspace-preview',
                  SHAREWAREZ_INITIALIZATION_COMPLETE='true', BACKUP_BEFORE_UPGRADE='false')

from flask import redirect, request, session
from sharewarez import create_app, db
from sharewarez.models import GlobalSettings, Library, User, UserPreference
from sharewarez.platform import LibraryPlatform

app = create_app()
app.config.update(TESTING=True, SECRET_KEY='settings-workspace-disposable-only',
                  TEMPLATES_AUTO_RELOAD=True)
app.jinja_env.auto_reload = True
with app.app_context():
    db.create_all()
    if not db.session.query(User).first():
        db.session.add_all([
            User(name='Settings admin', email='admin@settings.invalid', role='admin',
                 state=True, is_email_verified=True, password_hash='unused'),
            User(name='Settings member', email='member@settings.invalid', role='user',
                 state=True, is_email_verified=True, password_hash='unused'),
            Library(name='Settings preview library', platform=LibraryPlatform.PCWIN),
            GlobalSettings(setup_completed=True),
        ])
        db.session.commit()


@app.get('/_preview/session')
def preview_session():
    role = 'admin' if request.args.get('role', 'admin') == 'admin' else 'user'
    user = db.session.query(User).filter_by(role=role).first()
    session['_user_id'] = str(user.id)
    session['_fresh'] = True
    preference = db.session.query(UserPreference).filter_by(user_id=user.id).first()
    if preference:
        preference.theme = request.args.get('theme', 'default')
        db.session.commit()
    return redirect('/admin/settings' if role == 'admin' else '/settings_panel')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5019, use_reloader=False)
