"""Route ownership, shell isolation, aliases, and rendered heading contracts."""
from uuid import uuid4
import inspect
import re

from bs4 import BeautifulSoup
from flask_login import login_user
import pytest

from sharewarez.models import Game, GameIssue, GameRequest, GlobalSettings, Library, User
from sharewarez.platform import LibraryPlatform
from sharewarez.utils.admin_navigation import build_admin_navigation
from sharewarez.utils.admin_page_context import admin_page_context
from sharewarez.utils.worker_health import register_worker


@pytest.fixture
def workspace_admin(db_session):
    user = User(name='workspace-' + uuid4().hex, email=uuid4().hex + '@test.invalid',
                password_hash='unused', role='admin', is_email_verified=True)
    db_session.add(user)
    db_session.commit()
    return user


@pytest.mark.parametrize(('path', 'owner'), [
    ('/admin/library/add', 'libraries'), ('/admin/library/edit/preview', 'libraries'),
    ('/admin/themes/builder', 'themes'), ('/admin/themes/readme', 'themes'),
    ('/admin/collections/new', 'collections'), ('/admin/collections/1/edit', 'collections'),
    ('/admin/game-requests/1', 'requests'), ('/admin/issues/1', 'issues'),
    ('/admin/newsletter/1', 'newsletter'), ('/admin/discord_help', 'integrations'),
    ('/admin/settings?section=notifications', 'settings'), ('/scan_management', 'scan-manager'),
    ('/libraries', 'libraries'), ('/add_game_manual', 'scan-manager'),
])
def test_nested_pages_have_one_registry_owner(app, workspace_admin, path, owner):
    with app.test_request_context(path):
        login_user(workspace_admin)
        context = admin_page_context()
        assert context['owner'] == owner
        groups = build_admin_navigation({'enable_game_requests': True, 'enable_game_issues': True, 'enable_newsletter': True})
        active = [item for group in groups for item in group['items'] if item['active']]
        assert [item['key'] for item in active] == [owner]
        assert context['breadcrumbs'][-1]['url'] is None


@pytest.mark.parametrize('path', ['/library', '/settings_panel', '/issues', '/admin/not-a-real-route'])
def test_member_and_unknown_routes_do_not_acquire_admin_shell(app, workspace_admin, path):
    with app.test_request_context(path):
        login_user(workspace_admin)
        assert admin_page_context() is None


@pytest.mark.parametrize('path', ['/admin', '/admin/'])
def test_admin_root_preserves_authorization(client, workspace_admin, path):
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    assert client.get(path).location == '/admin/dashboard'


@pytest.mark.parametrize('path', ['/admin', '/admin/'])
def test_anonymous_admin_root_requires_login(client, path):
    assert '/login' in client.get(path).location


def test_dashboard_worker_tile_tracks_the_worker_heartbeat(client, workspace_admin):
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True

    for label, status in [('No worker heartbeat recorded', 'warning'), ('Worker heartbeat is current', 'healthy')]:
        if status == 'healthy':
            register_worker(str(uuid4()))
        response = client.get('/admin/dashboard')
        assert response.status_code == 200
        soup = BeautifulSoup(response.data, 'html.parser')
        tile = soup.select_one('a[href="/admin/background-jobs"]:has(.admin-health-status)')
        assert tile.find('small').get_text(strip=True) == label
        assert tile.select_one('.admin-health-status')['aria-label'] == status


def test_nested_editor_renders_parent_breadcrumb_and_selected_picker(client, workspace_admin):
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    response = client.get('/admin/themes/builder')
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert 'admin-ui' in soup.body['class']
    assert soup.select_one('.admin-breadcrumb a[href="/admin/themes"]')
    assert soup.select_one('.admin-page-picker option[selected]')['value'] == '/admin/themes'
    assert len(soup.select('.admin-workspace-nav a[aria-current="page"]')) == 1


def test_issue_validation_keeps_draft_and_bounded_return_filters(client, workspace_admin, db_session):
    library = Library(name='Issue test library', platform=LibraryPlatform.PCWIN)
    db_session.add(library)
    db_session.flush()
    game = Game(name='Issue test game', library_uuid=library.uuid)
    db_session.add(game)
    db_session.flush()
    issue = GameIssue(game_uuid=game.uuid, reporter_id=workspace_admin.id,
                      title='Original issue title', description='Original detailed report.', category='launch_problem')
    db_session.add(issue)
    db_session.commit()
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    response = client.post(f'/admin/issues/{issue.id}/update?status=all&q=retained&page=3&next=//evil.invalid',
                           data={'title': 'Draft issue title', 'description': 'short',
                                 'category': 'launch_problem', 'status': 'open'})
    assert response.status_code == 400
    soup = BeautifulSoup(response.data, 'html.parser')
    assert soup.select_one('[name="title"]')['value'] == 'Draft issue title'
    assert soup.select_one('[name="description"]').text == 'short'
    back = next(link['href'] for link in soup.select('a') if link.text == 'Back to Game issues')
    assert 'q=retained' in back and 'page=3' in back
    assert 'evil.invalid' not in back
    assert db_session.get(GameIssue, issue.id).title == 'Original issue title'


def test_failed_newsletter_keeps_message_and_recipient_selection(client, workspace_admin, db_session, monkeypatch):
    db_session.query(GlobalSettings).delete()
    db_session.add(GlobalSettings(settings={'enableNewsletterFeature': True}, smtp_enabled=True,
                                   smtp_default_sender='sender@test.invalid'))
    db_session.commit()
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    def fail_send(message):
        raise RuntimeError('Controlled test delivery failure')
    monkeypatch.setattr('sharewarez.routes_admin_ext.newsletter.mail.send', fail_send)
    response = client.post('/admin/newsletter', data={'subject': 'Retained newsletter subject',
                           'content': '<p>Retained newsletter content.</p>',
                           'recipients': workspace_admin.email, 'user': workspace_admin.email})
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert soup.select_one('#subject')['value'] == 'Retained newsletter subject'
    assert 'Retained newsletter content.' in soup.select_one('#editor').text
    assert soup.select_one('.userCheckbox[checked]')['value'] == workspace_admin.email
    assert b'Controlled test delivery failure' in response.data


def test_every_admin_rule_and_alias_denies_member_requests(app, client, workspace_admin, db_session):
    workspace_admin.role = 'user'
    db_session.commit()
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    checked = 0
    for rule in app.url_map.iter_rules():
        try:
            source = inspect.getsource(inspect.unwrap(app.view_functions[rule.endpoint]))
        except (OSError, TypeError):
            source = ''
        if not (rule.rule.startswith('/admin') or 'admin_required' in source):
            continue
        path = re.sub(r'<(?:int:)?[^>]+>', '1', rule.rule)
        for method in rule.methods - {'HEAD', 'OPTIONS'}:
            response = client.open(path, method=method, json={})
            assert response.status_code in (302, 400, 401, 403, 404), (rule.endpoint, method, response.status_code)
            checked += 1
    assert checked > 170


@pytest.mark.parametrize('action', ['retry-torrent', 'select-torrent'])
def test_lookup_actions_keep_bounded_request_return_filters(client, workspace_admin, db_session, action):
    item = GameRequest(game_name='Reviewed request', status='reviewing', request_type='new_game')
    db_session.add(item)
    db_session.commit()
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    response = client.post(f'/admin/game-requests/{item.id}/{action}?q=retained&sort=oldest&page=3&next=//evil.invalid')
    assert response.status_code == 302
    assert 'q=retained' in response.location and 'page=3' in response.location
    assert 'sort=oldest' in response.location and 'evil.invalid' not in response.location


def test_scan_manager_renders_live_image_queue_once(client, workspace_admin):
    with client.session_transaction() as session:
        session['_user_id'] = str(workspace_admin.id)
        session['_fresh'] = True
    response = client.get('/admin/scan_management?active_tab=image_queue')
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert len(soup.select('#imageQueue #image-table-body')) == 1
    assert soup.select_one('#imageQueue.active .image-queue-workspace')
    assert len(soup.select('script[src*="js/admin_manage_image_queue.js"]')) == 1
