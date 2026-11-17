"""Single source of truth for administrator navigation and search."""

from __future__ import annotations

from typing import Any

from flask import request, url_for


ADMIN_NAVIGATION: tuple[dict[str, Any], ...] = (
    {
        'key': 'overview',
        'label': 'Overview',
        'icon': 'fa-gauge-high',
        'items': (
            {
                'key': 'dashboard', 'label': 'Admin overview',
                'description': 'Review work that needs attention and instance health.',
                'icon': 'fa-gauge-high', 'endpoint': 'site.admin_dashboard',
                'keywords': 'dashboard health attention overview',
            },
        ),
    },
    {
        'key': 'library',
        'label': 'Library',
        'icon': 'fa-book-open',
        'items': (
            {
                'key': 'libraries', 'label': 'Libraries',
                'description': 'Add, edit, and organize game libraries.',
                'icon': 'fa-book', 'endpoint': 'library.admin_libraries',
                'keywords': 'games content platforms library',
                'match_paths': ('/admin/library/',),
            },
            {
                'key': 'scan-manager', 'label': 'Scan manager',
                'description': 'Run scans and manage file detection, schedules, and artwork.',
                'icon': 'fa-magnifying-glass', 'endpoint': 'main.admin_scan_management',
                'keywords': 'scan files folders filters extensions images metadata',
                'match_paths': ('/scan_management', '/admin/extensions', '/admin/edit_filters', '/admin/image_queue'),
            },
            {
                'key': 'collections', 'label': 'Collections',
                'description': 'Create curated and smart game collections.',
                'icon': 'fa-layer-group', 'endpoint': 'admin2.collections',
                'keywords': 'curated smart groups',
            },
            {
                'key': 'discovery', 'label': 'Discovery',
                'description': 'Choose and order the sections members discover.',
                'icon': 'fa-compass', 'endpoint': 'admin2.discovery_sections',
                'keywords': 'homepage sections featured discover',
            },
        ),
    },
    {
        'key': 'community',
        'label': 'Community',
        'icon': 'fa-users',
        'items': (
            {
                'key': 'users', 'label': 'Users',
                'description': 'Manage accounts, roles, quotas, and access.',
                'icon': 'fa-users-gear', 'endpoint': 'admin2.manage_users',
                'keywords': 'accounts roles members permissions quotas',
            },
            {
                'key': 'invitations', 'label': 'Invitations',
                'description': 'Create and review registration invitations.',
                'icon': 'fa-envelope-open-text', 'endpoint': 'admin2.manage_invites',
                'keywords': 'invites registration access',
            },
            {
                'key': 'whitelist', 'label': 'Whitelist',
                'description': 'Control which email addresses may register.',
                'icon': 'fa-list-check', 'endpoint': 'admin2.whitelist',
                'keywords': 'allowlist emails registration access',
            },
            {
                'key': 'requests', 'label': 'Game requests',
                'description': 'Review community demand and update request status.',
                'icon': 'fa-paper-plane', 'endpoint': 'game_requests.admin_requests',
                'keywords': 'requests demand editions members', 'feature_flag': 'enable_game_requests',
            },
            {
                'key': 'issues', 'label': 'Game issues',
                'description': 'Review reports, reply to users, and track resolutions.',
                'icon': 'fa-bug', 'endpoint': 'issues.admin_issues',
                'keywords': 'issues bugs reports problems support', 'feature_flag': 'enable_game_issues',
            },
        ),
    },
    {
        'key': 'appearance',
        'label': 'Appearance',
        'icon': 'fa-palette',
        'items': (
            {
                'key': 'branding', 'label': 'Branding',
                'description': 'Update the site name, logo, and identity.',
                'icon': 'fa-signature', 'endpoint': 'admin2.branding',
                'keywords': 'appearance logo title identity',
            },
            {
                'key': 'themes', 'label': 'Themes',
                'description': 'Install, build, edit, and select visual themes.',
                'icon': 'fa-palette', 'endpoint': 'admin2.manage_themes',
                'keywords': 'appearance colors visual design builder',
            },
            {
                'key': 'attract-mode', 'label': 'Attract mode',
                'description': 'Configure idle trailer playback and presentation.',
                'icon': 'fa-tv', 'endpoint': 'admin2.attract_mode_settings_page',
                'keywords': 'appearance trailers idle display experience',
            },
        ),
    },
    {
        'key': 'messaging',
        'label': 'Messaging',
        'icon': 'fa-envelope',
        'items': (
            {
                'key': 'newsletter', 'label': 'Newsletter',
                'description': 'Compose and review library announcements.',
                'icon': 'fa-newspaper', 'endpoint': 'admin2.newsletter',
                'keywords': 'communication campaigns announcements email',
                'feature_flag': 'enable_newsletter',
            },
            {
                'key': 'email-templates', 'label': 'Email templates',
                'description': 'Customize transactional email content.',
                'icon': 'fa-envelope', 'endpoint': 'admin2.email_templates',
                'keywords': 'communication messages templates email notifications',
            },
        ),
    },
    {
        'key': 'operations',
        'label': 'Operations',
        'icon': 'fa-server',
        'items': (
            {
                'key': 'downloads', 'label': 'Downloads',
                'description': 'Monitor downloads and manage download links.',
                'icon': 'fa-download', 'endpoint': 'download.manage_downloads',
                'keywords': 'downloads delivery transfers queue files',
            },
            {
                'key': 'download-cache', 'label': 'Download cache',
                'description': 'Manage resumable archive preparation and storage.',
                'icon': 'fa-box-archive', 'endpoint': 'download.manage_download_cache',
                'keywords': 'downloads cache archives resume storage builds',
            },
            {
                'key': 'jobs', 'label': 'Background jobs',
                'description': 'Monitor queued work, progress, and failures.',
                'icon': 'fa-list-check', 'endpoint': 'admin2.background_jobs',
                'keywords': 'jobs worker queue tasks failures schedules',
            },
            {
                'key': 'logs', 'label': 'System logs',
                'description': 'Search operational, audit, and security events.',
                'icon': 'fa-clipboard-list', 'endpoint': 'admin2.system_logs',
                'keywords': 'logs events audit errors warnings security',
            },
            {
                'key': 'status', 'label': 'Server status',
                'description': 'Review runtime, storage, database, and integration health.',
                'icon': 'fa-heart-pulse', 'endpoint': 'info.server_status',
                'keywords': 'server health storage database cpu memory diagnostics',
                'feature_flag': 'enable_server_status',
                'match_paths': ('/admin/server_status_page', '/admin/new_server_info'),
            },
            {
                'key': 'statistics', 'label': 'Statistics',
                'description': 'Review download, collection, and invitation trends.',
                'icon': 'fa-chart-column', 'endpoint': 'download.statistics',
                'keywords': 'analytics reporting trends activity',
            },
        ),
    },
    {
        'key': 'settings',
        'label': 'Settings',
        'icon': 'fa-sliders',
        'items': (
            {
                'key': 'settings', 'label': 'Application settings',
                'description': 'Configure global features and workflow policies.',
                'icon': 'fa-sliders', 'endpoint': 'admin2.settings',
                'keywords': 'settings configuration policies features notifications interface',
                'match_paths': ('/admin/new_server_settings',),
                'search_links': ({
                    'key': 'notification-rules', 'label': 'Notification rules',
                    'description': 'Choose which member and administrator events send alerts.',
                    'query_args': {'section': 'notifications'},
                    'keywords': 'notifications alerts email browser push discord event policy',
                },),
            },
            {
                'key': 'integrations', 'label': 'Integrations',
                'description': 'Connect email, metadata providers, Discord, and Webhooks.',
                'icon': 'fa-plug', 'endpoint': 'admin2.integrations',
                'keywords': 'smtp email igdb discord webhook credentials',
                'match_paths': ('/admin/smtp_settings', '/admin/igdb_settings', '/admin/discord_settings'),
            },
        ),
    },
)

# Nested endpoints belong to the same destination as their list/workspace.
# Titles describe pages, never new menu destinations. This metadata also feeds
# breadcrumbs and the route inventory; templates do not maintain another map.
ADMIN_CHILD_PAGES = {
    'dashboard': {'site.admin_root': 'Admin overview'},
    'libraries': {'library.libraries': 'Libraries', 'admin2.add_library': 'Add library',
                  'admin2.edit_library': 'Edit library',
                  'admin2.bulk_refresh_library_images': 'Refresh library artwork',
                  'admin2.bulk_refresh_library_metadata': 'Refresh library metadata',
                  'main.delete_full_library': 'Delete library',
                  'main.delete_library_progress': 'Library deletion progress',
                  'main.check_deletion_progress': 'Library deletion progress',
                  'apis.update_library_order': 'Library order'},
    'scan-manager': {'main.scan_management': 'Scan manager', 'admin2.edit_filters': 'Scanning filters',
                     'admin2.extensions': 'File extensions', 'admin2.image_queue': 'Image queue',
                     'games.add_game_manual': 'Identify game', 'games.attach_local_candidate': 'Attach local files',
                     'games.game_update_edit': 'Edit game update',
                     'main.edit_game_images': 'Edit game images', 'games.game_edit': 'Edit game',
                     'apis.browse_folders_ss': 'Browse scan folders', 'apis.manage_file_types': 'File types',
                     'admin2.bulk_refresh_hltb': 'Refresh completion times', 'admin2.refresh_game_hltb': 'Refresh completion times',
                     'main.delete_folder': 'Delete folder', 'main.delete_full_game': 'Delete game',
                     'main.delete_game_route': 'Delete game', 'main.refresh_game_metadata_updates': 'Refresh game metadata',
                     'main.toggle_ignore_status': 'Scan exclusion'},
    'collections': {'admin2.add_collection': 'New collection', 'admin2.edit_collection': 'Edit collection'},
    'requests': {'game_requests.admin_request_details': 'Request details', 'game_requests.admin_update_request': 'Request details',
                 'game_requests.admin_retry_torrent_lookup': 'Torrent source lookup', 'game_requests.admin_select_torrent_source': 'Torrent source selection'},
    'issues': {'issues.admin_issue_detail': 'Issue details', 'issues.admin_update_issue': 'Issue details',
               'issues.add_admin_comment': 'Issue conversation', 'issues.delete_issue': 'Delete issue'},
    'themes': {'admin2.theme_builder': 'Theme builder', 'admin2.theme_readme': 'Theme guide'},
    'newsletter': {'admin2.view_newsletter': 'Newsletter details'},
    'integrations': {'smtp.smtp_settings': 'Email connection', 'smtp.smtp_test': 'Email connection test',
                     'admin2.discord_help': 'Discord help', 'admin2.discord_settings': 'Discord connection',
                     'admin2.igdb_settings': 'Metadata providers'},
    'settings': {'admin2.new_server_settings': 'Application settings', 'admin2.test_torrent_catalogues': 'Catalogue sources',
                 'admin2.uploaded_torrent_catalogue': 'Uploaded catalogue'},
    'status': {'info.admin_server_status': 'Server status', 'info.new_server_info': 'Server status'},
}

ADMIN_CHILD_PAGES['scan-manager'].update(dict.fromkeys((
    'main.scan_folder', 'main.cancel_scan_job', 'main.restart_scan_job',
    'main.set_default_game_image', 'main.upload_image', 'main.delete_image',
    'main.delete_scan_job', 'main.clear_all_scan_jobs', 'main.delete_all_unmatched_folders',
    'main.update_unmatched_folder_status', 'main.clear_unmatched_entry',
    'main.refresh_game_images', 'main.check_image_refresh_progress',
    'games.resolve_metadata_conflict', 'admin2.delete_filter',
    'apis.scan_schedules', 'apis.scan_schedule', 'apis.scan_jobs_status',
    'apis.unmatched_folders',
), 'Scan manager'))
ADMIN_CHILD_PAGES['libraries'].update(dict.fromkeys((
    'apis.reorder_libraries', 'apis.move_game_to_library', 'admin2.preview_cropped_image',
), 'Libraries'))
ADMIN_CHILD_PAGES['downloads'] = dict.fromkeys((
    'apis.api_delete_download_request', 'apis.bulk_download_actions', 'download.delete_download_request',
), 'Downloads')
ADMIN_CHILD_PAGES['requests']['game_requests.request_library_games'] = 'Game requests'
ADMIN_CHILD_PAGES['statistics'] = {'admin2.get_hltb_statistics': 'Statistics'}
ADMIN_CHILD_PAGES['jobs'] = dict.fromkeys(('apis.background_jobs', 'apis.background_job',
                                         'apis.cancel_background_job', 'apis.retry_background_job'), 'Background jobs')


def resolve_admin_owner(endpoint, path):
    """Resolve a registered endpoint first, then the longest legacy route family."""
    if not endpoint:
        return None
    for group in ADMIN_NAVIGATION:
        for item in group['items']:
            if endpoint == item['endpoint'] or endpoint in ADMIN_CHILD_PAGES.get(item['key'], {}):
                return group, item
    # API/action and legacy paths share these existing owner route families.
    families = {
        'libraries': ('/admin/library/', '/admin/libraries', '/admin/api/library/'),
        'scan-manager': ('/admin/scan', '/scan_management', '/admin/edit_filters', '/admin/extensions', '/admin/image_queue', '/admin/api/image', '/admin/api/download_images', '/admin/api/delete_image', '/admin/api/clear_image', '/admin/api/fix_image'),
        'collections': ('/admin/collections', '/admin/api/collections'),
        'discovery': ('/admin/discovery', '/admin/api/discovery'),
        'users': ('/admin/users', '/admin/api/user/'),
        'invitations': ('/admin/manage_invites', '/admin/invitations'),
        'whitelist': ('/admin/whitelist',), 'requests': ('/admin/game-requests',),
        'issues': ('/admin/issues',), 'branding': ('/admin/branding',),
        'themes': ('/admin/themes',), 'attract-mode': ('/admin/attract_mode',),
        'newsletter': ('/admin/newsletter',), 'email-templates': ('/admin/email-templates',),
        'download-cache': ('/admin/download-cache',),
        'downloads': ('/admin/manage-downloads', '/admin/download-', '/admin/active-transfers'),
        'jobs': ('/admin/background-jobs',), 'logs': ('/admin/system_logs', '/admin/api/system_logs'),
        'statistics': ('/admin/statistics',),
        'status': ('/admin/server', '/admin/new_server_info'),
        'settings': ('/admin/settings', '/admin/new_server_settings', '/admin/torrent-catalogues'),
        'integrations': ('/admin/integrations', '/admin/smtp', '/admin/igdb', '/admin/discord', '/admin/test_'),
    }
    candidates = [(len(prefix), key) for key, prefixes in families.items() for prefix in prefixes if path.startswith(prefix)]
    if candidates:
        key = max(candidates)[1]
        return next((group, item) for group in ADMIN_NAVIGATION for item in group['items'] if item['key'] == key)
    return None


def build_admin_navigation(settings):
    """Resolve enabled admin destinations for templates and API search."""
    groups = []
    resolved_owner = resolve_admin_owner(request.endpoint, request.path)
    for group in ADMIN_NAVIGATION:
        items = []
        for definition in group['items']:
            flag = definition.get('feature_flag')
            if flag and not settings.get(flag, False):
                continue
            item = dict(definition)
            item['url'] = url_for(item['endpoint'], **item.get('query_args', {}))
            canonical_path = item['url'].split('?', 1)[0]
            prefixes = (canonical_path, *item.get('match_paths', ()))
            path_matches = any(
                request.path == prefix or request.path.startswith(prefix.rstrip('/') + '/')
                for prefix in prefixes
            )
            query_matches = all(
                request.args.get(key) == value
                for key, value in item.get('query_args', {}).items()
            )
            query_excluded = any(
                request.args.get(key) == value
                for key, value in item.get('exclude_query', {}).items()
            )
            item['active'] = (resolved_owner[1]['key'] == item['key'] if resolved_owner else path_matches) and query_matches and not query_excluded
            items.append(item)
        if items:
            resolved = dict(group)
            resolved['items'] = items
            resolved['active'] = any(item['active'] for item in items)
            groups.append(resolved)
    return groups


def flatten_admin_navigation(settings):
    destinations = []
    for group in build_admin_navigation(settings):
        for item in group['items']:
            destinations.append(item)
            # Section shortcuts remain searchable without duplicating navigation.
            for shortcut in item.get('search_links', ()):
                target = {**item, **shortcut}
                target['url'] = url_for(item['endpoint'], **target.get('query_args', {}))
                destinations.append(target)
    return destinations
