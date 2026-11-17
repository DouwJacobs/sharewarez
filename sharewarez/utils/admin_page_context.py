"""Admin shell context derived from navigation ownership, without database reads."""
from flask import request, url_for
from flask_login import current_user

from sharewarez.utils.admin_navigation import ADMIN_CHILD_PAGES, resolve_admin_owner


def admin_page_context():
    if not current_user.is_authenticated or current_user.role != 'admin':
        return None
    resolved = resolve_admin_owner(request.endpoint, request.path)
    if not resolved:
        if request.endpoint == 'admin2.admin_help':
            return {'title': 'Administrator guide', 'owner': None, 'group': 'Help',
                    'breadcrumbs': [{'label': 'Admin overview', 'url': url_for('site.admin_dashboard')},
                                    {'label': 'Administrator guide', 'url': None}]}
        return None
    group, owner = resolved
    title = ADMIN_CHILD_PAGES.get(owner['key'], {}).get(request.endpoint, owner['label'])
    nested = title != owner['label']
    crumbs = []
    if owner['key'] != 'dashboard':
        crumbs.append({'label': 'Admin overview', 'url': url_for('site.admin_dashboard')})
        if nested:
            crumbs.append({'label': owner['label'], 'url': url_for(owner['endpoint'])})
        crumbs.append({'label': title, 'url': None})
    return {'title': title, 'owner': owner['key'], 'group': group['label'], 'breadcrumbs': crumbs}
