"""Generate admin coverage from the configured Flask URL map, without requests.

Use an isolated DATABASE_URL. Classification is reviewable source evidence;
verification columns deliberately remain unverified until browser evidence exists.
"""
import inspect
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if 'test' not in os.environ.get('DATABASE_URL', ''):
    raise RuntimeError('Use an explicitly isolated test database')
os.environ.update(PYTEST_CURRENT_TEST='admin-route-inventory',
                  SHAREWAREZ_INITIALIZATION_COMPLETE='true')

from sharewarez import create_app


def owner(rule, endpoint):
    """Classify responses by their existing navigation owner, including APIs."""
    from sharewarez.utils.admin_navigation import resolve_admin_owner
    resolved = resolve_admin_owner(endpoint, rule)
    if resolved:
        return resolved[1]['key']
    return 'guide' if endpoint == 'admin2.admin_help' else 'REVIEW'



def main():
    app = create_app()
    rows = []
    for rule in sorted(app.url_map.iter_rules(), key=lambda value: (value.rule, value.endpoint)):
        view = app.view_functions[rule.endpoint]
        try:
            source = inspect.getsource(inspect.unwrap(view))
        except (TypeError, OSError):
            source = ''
        if not (rule.rule.startswith('/admin') or 'admin_required' in source or rule.endpoint in ('main.admin_scan_management', 'library.admin_libraries')):
            continue
        templates = re.findall(r"render_template\(\s*['\"]([^'\"]+)", source)
        templates = list(dict.fromkeys(templates))
        methods = ', '.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
        kind = 'page' if templates else 'download' if 'send_file(' in source or 'send_from_directory(' in source else 'redirect' if 'redirect(' in source and 'jsonify(' not in source else 'API' if 'GET' in methods else 'action'
        key = owner(rule.rule, rule.endpoint)
        pattern = 'editor' if any(value in rule.rule for value in ('/edit/', '/new', '/add', '/builder', 'settings', 'branding', 'integrations')) else 'record detail' if '<' in rule.rule else 'monitor/report' if key in ('jobs', 'logs', 'statistics', 'status', 'downloads', 'download-cache', 'dashboard') else 'list workspace'
        package = 'A03' if key in ('settings', 'integrations') else 'A04' if key in ('dashboard', 'libraries', 'scan-manager', 'collections', 'discovery') else 'A05' if key in ('users', 'invitations', 'whitelist', 'requests', 'issues') else 'A06' if key in ('branding', 'themes', 'attract-mode', 'newsletter', 'email-templates') else 'A07' if key != 'guide' else 'A08'
        rows.append((rule.rule, rule.endpoint, methods, kind, ', '.join(templates) or 'route response', key, pattern if kind == 'page' else 'owner contract', package))
    text = '# Admin route coverage\n\nGenerated from the running Flask URL map on 17 November 2026 using an isolated PostgreSQL fixture.\nSource classification is distinct from browser evidence. No requests or production writes are performed.\n\n'
    text += 'Invocation: `DATABASE_URL=<isolated-test-url> python scripts/admin_route_inventory.py`.\n\n'
    text += '| Rule | Endpoint | Methods | Response | Template/fragment | Parent owner | Pattern | Package | Desktop/mobile/default/dark/light |\n|---|---|---|---|---|---|---|---|---|\n'
    for row in rows:
        text += '| ' + ' | '.join('`'+value+'`' for value in row) + ' | Unverified |\n'
    text += '\n## Variant and modal coverage\n\nNew/edit and populated/empty variants, missing-record responses, local query/hash views, library deletion/refresh dialogs, user edit/delete, collection manual/smart modes, webhook editor/secrets, invitation actions, and scan recovery must be exercised with disposable records. API/actions/downloads inherit the listed owner and do not require invented pages.\n\n`admin_game_update.html` is used by `games.game_update_edit` at `/game/<game_uuid>/updates/<int:update_id>/edit` (GET/POST); it remains a supported editor.\n'
    Path('docs/ADMIN_ROUTE_COVERAGE.md').write_text(text)
    print(f'Classified {len(rows)} admin and admin-only alias rules; {sum(row[5] == "REVIEW" for row in rows)} need owner review.')


if __name__ == '__main__':
    main()
