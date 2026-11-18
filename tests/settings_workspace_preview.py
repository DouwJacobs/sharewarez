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

from flask import jsonify, redirect, request, session
from sharewarez import create_app, db, mail
from sharewarez.models import (BackgroundJob, Collection, CollectionGame, DiscoverySection,
                              DownloadArchive, DownloadRequest, DownloadTransfer,
                              Game, GameIssue, GameIssueComment, GameRequest, GameRequestUser,
                              GameUpdate, GlobalSettings, Image, Library, Newsletter,
                              UnmatchedFolder, User, UserPreference)
from sharewarez.platform import LibraryPlatform

app = create_app()
app.config.update(TESTING=True, SECRET_KEY='settings-workspace-disposable-only',
                  TEMPLATES_AUTO_RELOAD=True, MAIL_SUPPRESS_SEND=True)
app.jinja_env.auto_reload = True
mail_sends = []


def fixture_mail_send(message):
    """Explicitly stub delivery, including Mail state initialized before TESTING."""
    if app.config.get('PREVIEW_MAIL_FAILURE'):
        raise RuntimeError('Controlled preview mail failure')
    mail_sends.append(len(message.recipients))


mail.send = fixture_mail_send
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
    admin = db.session.query(User).filter_by(role='admin').first()
    member = db.session.query(User).filter_by(role='user').first()
    settings = db.session.query(GlobalSettings).first()
    settings.settings = {**(settings.settings or {}), 'enableGameRequests': True,
                         'enableGameIssues': True, 'enableNewsletterFeature': True,
                         'enableServerStatusFeature': True}
    settings.smtp_enabled = True
    settings.smtp_default_sender = 'preview@settings.invalid'
    settings.smtp_server = 'localhost'
    library = db.session.query(Library).first()
    if not db.session.query(Game).first():
        for index in range(3):
            game = Game(name=f'Admin preview game {index}', library_uuid=library.uuid,
                        summary='A disposable game for administrator interaction checks.')
            db.session.add(game)
        db.session.flush()
        game = db.session.query(Game).first()
        issue = GameIssue(game_uuid=game.uuid, reporter_id=member.id, category='launch_problem',
                          title='Preview launch failure with a long diagnostic title',
                          description='The disposable game does not launch. Diagnostic path: ' + '/folder' * 20)
        db.session.add(issue)
        db.session.flush()
        db.session.add(GameIssueComment(issue_id=issue.id, author_id=admin.id,
                                       body='Internal preview investigation', is_internal=True))
        game_request = GameRequest(igdb_id=2000000999, game_name='Preview requested game',
                                   summary='A disposable request.', platforms=['PC'], status='pending')
        db.session.add(game_request)
        db.session.flush()
        db.session.add(GameRequestUser(request_id=game_request.id, user_id=member.id))
        collection = Collection(name='Preview manual collection', slug='settings-preview-manual',
                                description='Disposable collection.', owner_id=admin.id)
        db.session.add(collection)
        db.session.flush()
        for index, game in enumerate(db.session.query(Game).all()):
            db.session.add(CollectionGame(collection_id=collection.id, game_uuid=game.uuid, display_order=index))
        db.session.add(Newsletter(subject='Preview newsletter', content='<p>Disposable newsletter content.</p>',
                                  sender_id=admin.id, recipient_count=1, recipients=[member.email], status='sent'))
        db.session.add(BackgroundJob(task_name='scan.library', queue='scan', status='failed',
                                     progress=30, error_message='Preview source unavailable', payload={'path': '/preview-only'}))
    if not db.session.query(DiscoverySection).first():
        for index, identifier in enumerate(['recently_added', 'popular', 'favorites']):
            db.session.add(DiscoverySection(name=identifier.replace('_', ' ').title(), identifier=identifier, display_order=index))
    if db.session.query(Library).count() < 2:
        db.session.add(Library(name='Second preview library', platform=LibraryPlatform.PCWIN))
    game = db.session.query(Game).first()
    archive = db.session.query(DownloadArchive).filter_by(cache_key='a' * 64).first()
    if archive is None:
        archive = DownloadArchive(id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', cache_key='a' * 64,
                                  source_path='/preview-only/archive', display_name='Preview failed archive',
                                  state='failed', source_bytes=1024, failure_message='Controlled missing source')
        db.session.add(archive)
        db.session.flush()
    if not db.session.query(DownloadRequest).first():
        download = DownloadRequest(user_id=member.id, game_uuid=game.uuid, archive_id=archive.id,
                                   status='failed', delivery_kind='cached_archive', download_size=1024)
        db.session.add(download)
        db.session.flush()
        db.session.add(DownloadTransfer(user_id=member.id, game_uuid=game.uuid,
                                        download_request_id=download.id, filename='Preview response.zip',
                                        status='completed', bytes_sent=1024, reserved_bytes=1024,
                                        expected_response_bytes=1024, end_reason='response_complete'))
    if not db.session.query(GameUpdate).first():
        db.session.add(GameUpdate(game_uuid=game.uuid, title='Preview update', version='1.1',
                                  file_path='/preview-only/update.zip'))
    if not db.session.query(UnmatchedFolder).first():
        db.session.add(UnmatchedFolder(id='settings-preview-candidate', library_uuid=library.uuid,
                                       candidate_game_uuid=game.uuid, folder_path='/preview-only/local-candidate',
                                       content_type='Games', status='Pending'))
    if not db.session.query(Image).filter_by(provider_image_id='admin-ui-preview').first():
        db.session.add(Image(game_uuid=game.uuid, image_type='cover', url='preview-only/cover.jpg',
                             provider_image_id='admin-ui-preview',
                             download_url='https://example.invalid/preview-cover.jpg'))
    db.session.commit()


@app.get('/_preview/session')
def preview_session():
    role = 'admin' if request.args.get('role', 'admin') == 'admin' else 'user'
    user = db.session.query(User).filter_by(role=role).first()
    session['_user_id'] = str(user.id)
    session['_fresh'] = True
    preference = db.session.query(UserPreference).filter_by(user_id=user.id).first()
    if not preference:
        preference = UserPreference(user_id=user.id)
        db.session.add(preference)
    preference.theme = request.args.get('theme', 'default')
    db.session.commit()
    return redirect('/admin/settings' if role == 'admin' else '/settings_panel')


@app.get('/_preview/manifest')
def preview_manifest():
    return jsonify(game=db.session.query(Game).first().uuid,
                   library=db.session.query(Library).first().uuid,
                   issue=db.session.query(GameIssue).first().id,
                   request=db.session.query(GameRequest).first().id,
                   collection=db.session.query(Collection).first().id,
                   newsletter=db.session.query(Newsletter).first().id,
                   update=db.session.query(GameUpdate).first().id,
                   candidate=db.session.query(UnmatchedFolder).first().id)


@app.get('/_preview/mail')
def preview_mail_state():
    app.config['PREVIEW_MAIL_FAILURE'] = request.args.get('fail') == '1'
    return jsonify(count=len(mail_sends), recipient_counts=mail_sends)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5019, use_reloader=False)
