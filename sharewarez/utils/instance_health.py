from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_, select, text

from sharewarez import db
from sharewarez.models import BackgroundJob, GlobalSettings
from sharewarez.utils.worker_health import worker_heartbeat_state


def _integration(name, configured, enabled=True, last_tested=None, settings_url='/admin/integrations', test_required=True):
    if not enabled:
        return {'name': name, 'status': 'disabled', 'message': 'Disabled', 'last_tested': None, 'settings_url': settings_url}
    if not configured:
        return {'name': name, 'status': 'warning', 'message': 'Configuration incomplete', 'last_tested': None, 'settings_url': settings_url}
    return {
        'name': name,
        'status': 'healthy' if last_tested or not test_required else 'warning',
        'message': 'Configured and tested' if last_tested else 'Configured' if not test_required else 'Configured; test recommended',
        'last_tested': last_tested,
        'settings_url': settings_url,
    }


def get_instance_diagnostics():
    """Aggregate safe, non-secret instance diagnostics without outbound requests."""
    db.session.execute(text('SELECT 1'))
    settings = db.session.execute(select(GlobalSettings).limit(1)).scalar_one_or_none()
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=10)
    stale_jobs = db.session.execute(
        select(func.count(BackgroundJob.id)).where(
            BackgroundJob.status == 'running',
            or_(BackgroundJob.heartbeat_at.is_(None), BackgroundJob.heartbeat_at < cutoff),
        )
    ).scalar_one()

    heartbeat = worker_heartbeat_state()
    job_status = 'healthy' if heartbeat and not stale_jobs else 'warning'
    if heartbeat is None:
        job_message = 'No worker heartbeat recorded'
    elif not heartbeat:
        job_message = 'Worker heartbeat is stale'
    else:
        job_message = 'Worker heartbeat is current'
    if stale_jobs:
        job_message = f'{job_message}. {stale_jobs} stale running job(s)'

    integrations = [
        _integration(
            'SMTP',
            bool(settings and settings.smtp_server and settings.smtp_port and settings.smtp_default_sender),
            bool(settings and settings.smtp_enabled),
            settings.smtp_last_tested if settings else None, settings_url='/admin/integrations#email',
        ),
        _integration(
            'Discord', bool(settings and settings.discord_webhook_url),
            last_tested=None, settings_url='/admin/integrations#discord', test_required=False,
        ),
        _integration(
            'IGDB', bool(settings and settings.igdb_client_id and settings.igdb_client_secret),
            last_tested=settings.igdb_last_tested if settings else None,
            settings_url='/admin/integrations#igdb',
        ),
    ]
    return {
        'overall': 'warning' if job_status == 'warning' or any(x['status'] == 'warning' for x in integrations) else 'healthy',
        'database': {'status': 'healthy', 'message': 'Database query succeeded'},
        'jobs': {
            'status': job_status,
            'message': job_message,
        },
        'integrations': integrations,
        'checked_at': datetime.now(timezone.utc),
    }
