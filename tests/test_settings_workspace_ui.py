"""Rendered ownership contract, including synthesized settings and excluded uploads."""
import json
from pathlib import Path
import re
from uuid import uuid4

from bs4 import BeautifulSoup

from sharewarez.models import User
from sharewarez.utils.settings_sections import SECTION_KEYS


def test_settings_have_one_rendered_owner(app, client, db_session):
    user = User(name='settings-' + uuid4().hex, email=uuid4().hex + '@test.invalid',
                role='admin', is_email_verified=True, password_hash='unused')
    db_session.add(user)
    db_session.commit()
    with client.session_transaction() as session:
        session['_user_id'] = str(user.id)
        session['_fresh'] = True
    response = client.get('/admin/settings')
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert len(soup.select('h1')) == 1
    main = soup.select_one('main')
    assert soup.select_one('h1')['id'] == main['aria-labelledby']
    assert len(soup.select('#settingsForm')) == 1
    assert not soup.select('#settingsForm form')
    controller = (Path(__file__).parents[1] / 'sharewarez/setup/default_theme/js/admin_manage_server_settings.js').read_text()
    registry = re.search(r'const registry = (\{.*?\});', controller, re.S)[1]
    registry = json.loads(re.sub(r'(\w+):', r'"\1":', registry).replace("'", '"'))
    assert {k: set(v) for k, v in registry.items()} == SECTION_KEYS
    for section, keys in SECTION_KEYS.items():
        panel = soup.select_one(f'[data-settings-panel="{section}"]')
        assert panel is not None
        assert len(panel.select('h2')) == 1
        for key in keys - {'mobileNavOrder', 'notificationPolicy'}:
            controls = soup.select(f'#{key}')
            assert len(controls) == 1, key
            assert panel.select_one(f'#{key}') is not None
    assert len(soup.select('.mobile-nav-slot')) == 4
    assert soup.select('[data-notification-event] [data-notification-channel]')
    assert 'torrentCatalogueFile' not in sum(registry.values(), [])


def test_shared_workspace_assets_are_scoped():
    root = Path(__file__).parents[1] / 'sharewarez'
    css = (root / 'setup/default_theme/css/settings-workspace.css').read_text()
    assert '@media(max-width:1000px)' in css
    assert 'settings-workspace-page' in css
    assert 'position:fixed' not in css
