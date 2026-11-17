"""Route ownership, shell isolation, aliases, and rendered heading contracts."""
from uuid import uuid4

from bs4 import BeautifulSoup
from flask_login import login_user
import pytest

from sharewarez.models import User
from sharewarez.utils.admin_navigation import build_admin_navigation
from sharewarez.utils.admin_page_context import admin_page_context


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
