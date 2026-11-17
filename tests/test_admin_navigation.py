import pytest

from sharewarez.utils.admin_navigation import ADMIN_NAVIGATION, build_admin_navigation, flatten_admin_navigation


def test_admin_navigation_metadata_has_unique_groups_and_destinations():
    group_keys = [group['key'] for group in ADMIN_NAVIGATION]
    item_keys = [item['key'] for group in ADMIN_NAVIGATION for item in group['items']]

    assert group_keys == ['overview', 'library', 'community', 'appearance', 'messaging', 'operations', 'settings']
    assert len(group_keys) == len(set(group_keys))
    assert len(item_keys) == len(set(item_keys))
    assert all(item['label'] and item['description'] and item['icon'] for group in ADMIN_NAVIGATION for item in group['items'])


@pytest.mark.parametrize('path', ['/admin/settings', '/admin/new_server_settings'])
def test_notification_rules_have_one_searchable_settings_owner(app, path):
    settings = {
        'enable_game_requests': True,
        'enable_game_issues': True,
        'enable_server_status': True,
        'enable_newsletter': True,
    }
    with app.test_request_context(path + '?section=notifications'):
        groups = build_admin_navigation(settings)
        search = flatten_admin_navigation(settings)

    messaging = next(group for group in groups if group['key'] == 'messaging')
    settings_group = next(group for group in groups if group['key'] == 'settings')
    notification_rules = next(item for item in search if item['key'] == 'notification-rules')
    application_settings = next(item for item in settings_group['items'] if item['key'] == 'settings')

    assert notification_rules['url'] == '/admin/settings?section=notifications'
    assert application_settings['active'] is True
    assert messaging['active'] is False
    assert settings_group['active'] is True
    assert sum(item['active'] for group in groups for item in group['items']) == 1
    assert all(item['key'] != 'notification-rules' for item in messaging['items'])


def test_feature_flags_remove_disabled_admin_destinations(app):
    with app.test_request_context('/admin/dashboard'):
        groups = build_admin_navigation({})

    keys = {item['key'] for group in groups for item in group['items']}
    assert {'requests', 'issues', 'status', 'newsletter'}.isdisjoint(keys)
    assert {'dashboard', 'libraries', 'settings', 'integrations'} <= keys
