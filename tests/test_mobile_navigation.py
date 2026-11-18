from pathlib import Path


def test_mobile_navigation_is_accessible_and_theme_aware():
    template = Path('sharewarez/templates/base.html').read_text()
    css = Path('sharewarez/setup/default_theme/css/mobile.css').read_text()

    assert 'class="mobile-bottom-nav" aria-label="Primary navigation"' in template
    assert template.count('aria-current="page"') >= 5
    assert 'env(safe-area-inset-bottom)' in css
    assert '--theme-sidebar-top' in css
    assert '.mobile-bottom-nav > a.active' in css
    assert 'class="mobile-more"' in template
    desktop_admin = '<span class="link-text">Admin</span>'
    mobile_admin = '<i class="fas fa-shield-halved" aria-hidden="true"></i><span>Admin</span>'
    assert desktop_admin in template
    assert mobile_admin in template
    assert '<span>Administration</span>' not in template
    assert '#sidebarBackdrop' in css and 'display: none !important' in css
    assert '@media (min-width: 769px)' in css


def test_mobile_navigation_order_has_admin_controls():
    template = Path('sharewarez/templates/partials/settings/interface.html').read_text()
    javascript = Path('sharewarez/setup/default_theme/js/admin_manage_server_settings.js').read_text()

    assert template.count('class="form-select mobile-nav-slot"') == 1
    assert '{% for slot in range(1, 5) %}' in template
    assert "result[key]=selected.concat" in javascript
    assert "selected.includes(option.value)" in javascript


def test_mobile_pages_use_one_shared_outer_gutter():
    css = Path('sharewarez/setup/default_theme/css/mobile.css').read_text()

    assert 'CANONICAL MOBILE PAGE GUTTER' in css
    assert '--mobile-page-gutter: 12px' in css
    assert '.admin_manage_libraries-library-container' in css
    assert '.container-settings-dashboard > .container' in css
    assert '#content .favorites-page {' not in css
    assert 'margin-right: 0 !important' in css
    assert 'margin-left: 0 !important' in css


def test_featured_carousel_supports_directional_touch_swipes():
    javascript = Path('sharewarez/setup/default_theme/js/games/discover.js').read_text()
    css = Path('sharewarez/setup/default_theme/css/games/discover.css').read_text()

    assert "carousel.addEventListener('touchstart'" in javascript
    assert "carousel.addEventListener('touchend'" in javascript
    assert 'Math.abs(deltaX) >= 48' in javascript
    assert 'touch-action: pan-y' in css


def test_primary_routes_use_shared_page_layout_primitives():
    components = Path('sharewarez/setup/default_theme/css/components.css').read_text()
    templates = [
        Path('sharewarez/templates/games/discover.html'),
        Path('sharewarez/templates/games/library_browser.html'),
        Path('sharewarez/templates/games/favorites.html'),
        Path('sharewarez/templates/games/manage_downloads.html'),
        Path('sharewarez/templates/requests/requests.html'),
        Path('sharewarez/templates/admin/admin_dashboard.html'),
        Path('sharewarez/templates/admin/admin_manage_users.html'),
        Path('sharewarez/templates/admin/admin_manage_libraries.html'),
    ]

    for primitive in ('.app-page', '.app-page-header', '.app-surface', '.app-stack'):
        assert primitive in components
    for template in templates:
        assert 'app-page' in template.read_text(), template


def test_user_surfaces_follow_the_unified_card_structure():
    requests = Path('sharewarez/templates/requests/requests.html').read_text()
    downloads = Path('sharewarez/templates/games/manage_downloads.html').read_text()
    favorites_css = Path('sharewarez/setup/default_theme/css/games/favorites.css').read_text()

    assert 'Community wishlist' not in requests
    assert 'request-main-card' in requests
    assert requests.index('requestSearchForm') < requests.index('My requests')
    assert downloads.index("page_header('My downloads'") < downloads.index('downloads-panel')
    assert '.favorites-empty-state' in favorites_css
    assert 'background: transparent' in favorites_css


def test_help_accordion_is_scoped_keyboard_accessible_and_theme_aware():
    template = Path('sharewarez/templates/site/site_help.html').read_text()
    css = Path('sharewarez/setup/default_theme/css/site/help.css').read_text()

    assert "querySelectorAll('.help-card > .card-header')" in template
    assert "event.key === 'Enter' || event.key === ' '" in template
    assert 'Auto-expand all cards' not in template
    assert "checklistStorageKey = 'gamelibrary-help-checklist'" in template
    assert "legacyChecklistStorageKey = 'sharewarez-help-checklist'" in template
    assert 'localStorage.getItem(legacyChecklistStorageKey)' in template
    assert '.help-card > .card-header' in css
    assert 'var(--theme-card-background' in css
    assert '.help-card kbd' in css
    assert 'grid-template-columns: minmax(0, 1fr)' in css
    assert '.help-card { align-self: start; }' in css


def test_shared_page_header_only_uses_flex_for_standard_actions():
    css = Path('sharewarez/setup/default_theme/css/components.css').read_text()
    dashboard = Path('sharewarez/templates/admin/admin_dashboard.html').read_text()

    assert '.app-page-header:has(> .app-page-actions)' in css
    assert "class_name='admin-overview-header'" in dashboard
    components = Path('sharewarez/templates/partials/ui_components.html').read_text()
    header = components.split('{% macro admin_page_header', 1)[1]
    assert '<div>' in header


def test_library_keeps_shared_desktop_page_centering():
    css = Path('sharewarez/setup/default_theme/css/games/library_browser.css').read_text()
    desktop_rules = css.split('@media (max-width: 768px)', 1)[0]

    assert '.library-browser-page {' not in desktop_rules


def test_ui_consistency_feature_uses_shared_theme_and_navigation_patterns():
    base = Path('sharewarez/templates/base.html').read_text()
    favorites = Path('sharewarez/templates/games/favorites.html').read_text()
    favorites_css = Path('sharewarez/setup/default_theme/css/games/favorites.css').read_text()
    settings = Path('sharewarez/templates/settings/settings_panel.html').read_text()
    settings_css = Path('sharewarez/setup/default_theme/css/settings/settings_panel.css').read_text()
    theme_components = Path('sharewarez/setup/default_theme/css/theme-components.css').read_text()

    mobile_more = base.split('class="mobile-more-menu"', 1)[1]
    assert mobile_more.index('Notifications') < mobile_more.index('Help')
    assert "'/admin/smtp_settings': 'SMTP settings'" in base
    assert "'admin2.background_jobs': 'Background jobs'" in base
    assert 'admin-breadcrumb-current' in base

    assert 'app-page library-browser-page favorites-page' in favorites
    assert "include 'games/library_cards.html'" in favorites
    assert '.discovery-favorites-container.is-empty .favorites-empty-state' in favorites_css

    assert settings.count('class="settings-section"') == 3
    assert 'class="settings-form app-surface"' in settings
    assert 'settings-panel-page' in settings
    assert 'import form_field' in settings
    assert "page_header('Account settings'" in settings
    assert 'form_field(form.library_view' in settings
    assert 'GameStack' not in settings
    assert '@media (max-width: 768px)' in settings_css
    assert 'grid-template-columns: repeat(2, minmax(0, 1fr))' in settings_css

    assert '#content :is(' in theme_components
    assert '.filter-select' in theme_components


def test_admin_dashboard_uses_responsive_operational_layout():
    template = Path('sharewarez/templates/admin/admin_dashboard.html').read_text()
    css = Path('sharewarez/setup/default_theme/css/admin/admin_dashboard.css').read_text()

    assert 'dashboard_metrics' in template
    assert 'dashboard_attention' in template
    assert 'dashboard_health' in template
    assert template.count('app-surface admin-') == 2
    assert 'data-toggle="tooltip"' not in template
    assert 'btn-circle' not in template
    assert '.admin-overview-metrics' in css
    assert '.admin-overview-workspace' in css
    assert '.admin-attention-panel' in css
    assert '.admin-health-panel' in css
    assert 'grid-template-columns: repeat(5, minmax(0, 1fr))' in css
    assert '@media (max-width: 620px)' in css
