"""Persistent background-job queue primitives."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import socket
import time
from typing import Callable

from flask import current_app
from sqlalchemy import or_, select

from sharewarez import db
from sharewarez.models import BackgroundJob


JobHandler = Callable[["JobContext", dict], dict | None]
_handlers: dict[str, JobHandler] = {}

JOB_DISPLAY_NAMES = {
    'requests.torrent_lookup': 'Find torrent for game request',
    'requests.torrent_enrich': 'Enrich automatically fulfilled game',
    'system.noop': 'System check',
    'library.scan': 'Library scan',
    'library.bulk_metadata_refresh': 'Bulk metadata refresh',
    'library.bulk_image_refresh': 'Bulk image refresh',
    'game.refresh_images': 'Refresh game artwork',
    'notifications.send_email': 'Send notification email',
    'notifications.send_push': 'Send browser notification',
    'notifications.send_discord': 'Send Discord notification',
    'notifications.send_webhook': 'Send outbound webhook',
    'download.archive.build': 'Prepare resumable download',
}


def job_display_name(task_name):
    return JOB_DISPLAY_NAMES.get(task_name, task_name.replace('.', ' ').replace('_', ' ').title())


class JobCancelled(Exception):
    """Raised cooperatively when cancellation has been requested."""


def register_task(name: str):
    def decorator(handler: JobHandler):
        if name in _handlers:
            raise RuntimeError(f"Background task already registered: {name}")
        _handlers[name] = handler
        return handler
    return decorator


def enqueue(
    task_name, payload=None, *, queue='default', max_attempts=3, created_by_id=None,
    commit=True,
):
    if task_name not in _handlers:
        raise ValueError(f"Unknown background task: {task_name}")
    if not 1 <= max_attempts <= 10:
        raise ValueError("max_attempts must be between 1 and 10")
    job = BackgroundJob(
        task_name=task_name,
        payload=payload or {},
        queue=queue,
        max_attempts=max_attempts,
        created_by_id=created_by_id,
    )
    db.session.add(job)
    if commit:
        db.session.commit()
    else:
        db.session.flush()
    return job


def cancel_job(job: BackgroundJob):
    """Request cancellation while preserving cooperative worker shutdown."""
    job = db.session.execute(select(BackgroundJob).where(BackgroundJob.id == job.id).with_for_update().execution_options(populate_existing=True)).scalar_one()
    if job.status not in {'queued', 'running'}:
        raise ValueError('Job is not cancellable')
    job.cancel_requested = True
    job.progress_message = 'Cancellation requested'
    if job.status == 'queued':
        job.status = 'cancelled'
        job.completed_at = datetime.now(timezone.utc)
        job.error_message = 'Cancellation requested'
        _mark_archive_job_terminal(job)
    db.session.commit()
    if job.task_name == 'library.scan':
        from sharewarez.utils.scan_lifecycle import mark_scan_cancellation
        mark_scan_cancellation(job)
    return job


def retry_job(job: BackgroundJob):
    """Reset a terminal job so the worker can claim it again."""
    job = db.session.execute(select(BackgroundJob).where(BackgroundJob.id == job.id).with_for_update().execution_options(populate_existing=True)).scalar_one()
    if job.status not in {'failed', 'cancelled'}:
        raise ValueError('Only failed or cancelled jobs can be retried')
    job.status = 'queued'
    job.cancel_requested = False
    job.attempts = 0
    job.available_at = datetime.now(timezone.utc)
    job.started_at = job.completed_at = job.heartbeat_at = None
    job.locked_by = None
    job.error_message = None
    job.progress = 0
    job.progress_message = 'Retry queued'
    job.result = None
    db.session.commit()
    return job


def claim_next(worker_id: str, queue='default'):
    """Atomically claim one runnable job using PostgreSQL row locking."""
    now = datetime.now(timezone.utc)
    job = db.session.execute(
        select(BackgroundJob)
        .where(
            BackgroundJob.queue == queue,
            BackgroundJob.status == 'queued',
            BackgroundJob.available_at <= now,
        )
        .order_by(BackgroundJob.created_at.asc())
        .with_for_update(skip_locked=True)
        .limit(1)
    ).scalar_one_or_none()
    if job is None:
        db.session.rollback()
        return None
    job.status = 'running'
    job.attempts += 1
    job.started_at = job.started_at or now
    job.heartbeat_at = now
    job.locked_by = worker_id
    job.error_message = None
    db.session.commit()
    return job


@dataclass
class JobContext:
    job_id: str
    worker_id: str
    _last_cancel_check: float = field(default=0.0, init=False, repr=False)

    def _job(self, *, refresh=False):
        job = db.session.get(BackgroundJob, self.job_id)
        if job is not None and refresh:
            db.session.refresh(job)
        if job is None or job.locked_by != self.worker_id:
            raise JobCancelled("Job ownership was lost")
        return job

    def heartbeat(self, progress=None, message=None):
        job = self._job(refresh=True)
        if job.cancel_requested:
            raise JobCancelled("Cancellation requested")
        if progress is not None:
            job.progress = max(0, min(100, int(progress)))
        if message is not None:
            job.progress_message = str(message)[:255]
        job.heartbeat_at = datetime.now(timezone.utc)
        db.session.commit()

    def check_cancelled(self, *, force=False):
        now = time.monotonic()
        if not force and now - self._last_cancel_check < 1:
            return
        self._last_cancel_check = now
        job = self._job(refresh=True)
        if job.cancel_requested:
            raise JobCancelled("Cancellation requested")


def execute(job: BackgroundJob, worker_id: str):
    handler = _handlers.get(job.task_name)
    if handler is None:
        _fail_or_retry(job.id, worker_id, f"Unknown background task: {job.task_name}", retry=False)
        return
    context = JobContext(job.id, worker_id)
    try:
        result = handler(context, job.payload or {})
        context.check_cancelled(force=True)
        current = db.session.execute(select(BackgroundJob).where(BackgroundJob.id == job.id).with_for_update().execution_options(populate_existing=True)).scalar_one()
        if current.locked_by != worker_id or current.cancel_requested:
            raise JobCancelled('Cancellation requested or job ownership lost')
        if job.task_name == 'library.scan' and result and not result.get('skipped'):
            from sharewarez.utils.incremental_scanning import save_scan_state
            save_scan_state(result['library_uuid'], result['folder_path'], result['scan_mode'],
                            result['fingerprint'], result['entry_count'], result['total_size'], commit=False)
        current.status = 'completed'
        current.result = result or {}
        current.progress = 100
        current.completed_at = datetime.now(timezone.utc)
        current.heartbeat_at = current.completed_at
        current.locked_by = None
        db.session.commit()
    except JobCancelled as exc:
        db.session.rollback()
        current = db.session.get(BackgroundJob, job.id)
        if current and current.locked_by == worker_id:
            current.status = 'cancelled'
            current.error_message = str(exc)
            current.completed_at = datetime.now(timezone.utc)
            current.locked_by = None
            _mark_archive_job_terminal(current)
            db.session.commit()
            if current.task_name == 'library.scan':
                from sharewarez.utils.scan_lifecycle import mark_scan_cancellation
                mark_scan_cancellation(current)
    except Exception as exc:
        current_app.logger.exception("Background job %s failed", job.id)
        db.session.rollback()
        if job.task_name == 'library.scan':
            from sharewarez.utils.scan_lifecycle import mark_scan_failed
            mark_scan_failed(job.id, str(exc))
        _fail_or_retry(job.id, worker_id, str(exc), retry=True)


def _fail_or_retry(job_id, worker_id, message, *, retry):
    job = db.session.get(BackgroundJob, job_id)
    if job is None or job.locked_by != worker_id:
        return
    now = datetime.now(timezone.utc)
    job.error_message = message[:4000]
    job.locked_by = None
    if retry and not job.cancel_requested and job.attempts < job.max_attempts:
        job.status = 'queued'
        job.available_at = now + timedelta(seconds=min(300, 2 ** job.attempts))
        job.progress_message = f"Retry {job.attempts + 1} of {job.max_attempts} scheduled"
        _mark_archive_job_retrying(job)
    else:
        job.status = 'cancelled' if job.cancel_requested else 'failed'
        job.completed_at = now
        _mark_archive_job_terminal(job)
    db.session.commit()


def _mark_archive_job_terminal(job):
    if job.task_name != 'download.archive.build':
        return
    from sharewarez.models import DownloadArchive, DownloadRequest

    archive_id = str((job.payload or {}).get('archive_id') or '')
    archive = db.session.get(DownloadArchive, archive_id) if archive_id else None
    if archive is None:
        return
    archive.state = 'failed'
    archive.build_job_id = None
    if not archive.failure_code:
        archive.failure_code = 'build_cancelled' if job.status == 'cancelled' else 'build_failed'
        archive.failure_message = job.error_message or 'Archive preparation did not complete.'
    db.session.query(DownloadRequest).filter(
        DownloadRequest.archive_id == archive.id,
        DownloadRequest.status == 'processing',
    ).update({'status': 'failed'}, synchronize_session=False)


def _mark_archive_job_retrying(job):
    if job.task_name != 'download.archive.build':
        return
    from sharewarez.models import DownloadArchive

    archive_id = str((job.payload or {}).get('archive_id') or '')
    archive = db.session.get(DownloadArchive, archive_id) if archive_id else None
    if archive is not None:
        archive.state = 'queued'
        archive.build_job_id = job.id


def recover_stale_jobs(stale_after_seconds=120):
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=stale_after_seconds)
    jobs = db.session.execute(
        select(BackgroundJob).where(
            BackgroundJob.status == 'running',
            or_(BackgroundJob.heartbeat_at.is_(None), BackgroundJob.heartbeat_at < cutoff),
        ).with_for_update(skip_locked=True)
    ).scalars().all()
    for job in jobs:
        job.locked_by = None
        if job.cancel_requested:
            job.status = 'cancelled'
            job.completed_at = datetime.now(timezone.utc)
            job.error_message = 'Cancellation requested'
            _mark_archive_job_terminal(job)
        elif job.attempts < job.max_attempts:
            job.status = 'queued'
            job.available_at = datetime.now(timezone.utc)
            job.progress_message = 'Recovered after worker interruption'
            _mark_archive_job_retrying(job)
        else:
            job.status = 'failed'
            job.error_message = 'Worker stopped before the job completed'
            job.completed_at = datetime.now(timezone.utc)
            _mark_archive_job_terminal(job)
    job_ids = [job.id for job in jobs]
    db.session.commit()
    from sharewarez.utils.scan_lifecycle import recover_scan_details
    recover_scan_details(job_ids, all_running=stale_after_seconds == 0)
    return len(jobs)


def worker_identity():
    return f"{socket.gethostname()}:{id(db)}"


@register_task('system.noop')
def noop_task(context, payload):
    context.heartbeat(100, 'Completed')
    return {'echo': payload}


@register_task('notifications.send_email')
def send_notification_email_task(context, payload):
    """Deliver a rendered notification if the recipient still allows it."""
    from sharewarez.models import User
    from sharewarez.utils.notification_events import EVENTS, channel_enabled, personal_preferences
    from sharewarez.utils.smtp import send_email

    recipient = str(payload.get('recipient') or '').strip()
    subject = str(payload.get('subject') or '').strip()
    html = str(payload.get('html') or '')
    if not recipient or not subject or not html:
        raise ValueError('Email job payload is incomplete.')

    context.heartbeat(25, 'Checking email preferences')
    event_type = payload.get('event_type')
    if 'user_id' not in payload and 'event_type' not in payload:
        # Older jobs only stored the address. Honor any email opt-out because
        # the event that generated the message cannot be identified reliably.
        user = db.session.execute(select(User).where(User.email == recipient)).scalar_one_or_none()
        allowed = user is not None and all(
            channels['email'] for channels in personal_preferences(user).values()
        )
    else:
        user = db.session.get(User, payload.get('user_id')) if payload.get('user_id') else None
        allowed = user is not None and event_type in EVENTS and channel_enabled(user, event_type, 'email')

    if not allowed or user is None or not user.state or user.email.strip() != recipient:
        context.heartbeat(100, 'Email skipped because the recipient or preferences changed')
        return {'sent': False}

    sent = send_email(recipient, subject, html, show_feedback=False)
    context.heartbeat(100, 'Email sent' if sent else 'Email delivery skipped')
    return {'sent': bool(sent)}


@register_task('notifications.send_push')
def send_notification_push_task(context, payload):
    from sharewarez.utils.web_push import send_push_notifications

    context.heartbeat(20, 'Sending browser notification')
    delivered = send_push_notifications(
        payload.get('user_ids') or [], payload.get('title') or '',
        payload.get('message') or '', payload.get('link_url'),
    )
    return {'delivered': delivered}


@register_task('notifications.send_discord')
def send_notification_discord_task(context, payload):
    from discord_webhook import DiscordEmbed, DiscordWebhook
    from sharewarez.models import GlobalSettings, NotificationEvent

    event = db.session.get(NotificationEvent, payload.get('event_id'))
    settings = db.session.execute(select(GlobalSettings)).scalars().first()
    if event is None or settings is None or not settings.discord_webhook_url:
        return {'sent': False}
    context.heartbeat(20, 'Sending Discord notification')
    webhook = DiscordWebhook(url=settings.discord_webhook_url, rate_limit_retry=True)
    webhook.add_embed(DiscordEmbed(
        title=event.title, description=event.message,
        url=((settings.site_url or '').rstrip('/') + (event.link_url or '')),
        color='03b2f8',
    ))
    webhook.execute()
    return {'sent': True}


@register_task('notifications.send_webhook')
def send_outbound_webhook_task(context, payload):
    from sharewarez.utils.outbound_webhooks import deliver_webhook

    job = context._job(refresh=True)
    context.heartbeat(20, 'Sending outbound webhook')
    return deliver_webhook(
        payload.get('delivery_id'), final_attempt=job.attempts >= job.max_attempts,
    )


@register_task('download.archive.build')
def build_download_archive_task(context, payload):
    from sharewarez.utils.download_cache import build_archive

    archive_id = str(payload.get('archive_id') or '')
    if not archive_id:
        raise ValueError('Archive job payload is incomplete.')
    return build_archive(context, archive_id)


@register_task('library.scan')
def library_scan_task(context, payload):
    """Own one fresh scan detail per durable execution attempt."""
    from sharewarez.models import Library, AllowedFileType, ScanJob
    from sharewarez.utilities import scan_and_add_games
    from sharewarez.utils.scan_targets import resolve_scan_target, validate_scan_options, SCAN_OPTIONS
    from sharewarez.utils.scan_lifecycle import create_scan_detail, finish_scan, ScanRunError, recover_scan_details
    from sharewarez.utils.incremental_scanning import filesystem_fingerprint, has_changed
    from sharewarez.utils.scan_execution import _check

    library_uuid = payload.get('library_uuid')
    library = db.session.get(Library, library_uuid) if library_uuid else None
    if library is None:
        raise ValueError('Library not found.')
    owner = context._job(refresh=True)
    recover_scan_details([owner.id])
    options = {key: payload.get(key, False) for key in SCAN_OPTIONS}
    detail = create_scan_detail(str(payload.get('folder_path') or ''), payload.get('scan_mode', 'folders'), library_uuid, options, owner)
    detail_id = detail.id
    try:
        validate_scan_options(options)
        if type(payload.get('force_scan', False)) is not bool:
            raise ValueError('force_scan must be a boolean')
        extensions = db.session.execute(select(AllowedFileType.value)).scalars().all()
        target = resolve_scan_target(payload.get('folder_path'), payload.get('scan_mode', 'folders'), extensions=extensions)
        context.heartbeat(1, f'Indexing {library.name}')
        fingerprint, entry_count, total_size = filesystem_fingerprint(target.path, context)
        force_scan = payload.get('force_scan', False) or any(options[key] for key in SCAN_OPTIONS if key != 'fetch_hltb')
        _check(detail_id, context)
        if not force_scan and not has_changed(library_uuid, target.path, target.mode, fingerprint):
            result = finish_scan(detail_id, 'skipped', 'No filesystem changes.')
            return {**result, 'library_uuid': library_uuid, 'folder_path': target.path, 'skipped': True, 'entry_count': entry_count, 'total_size': total_size}
        context.heartbeat(10, f'Scanning {library.name}')
        result = scan_and_add_games(target.path, scan_mode=target.mode, library_uuid=library_uuid,
                                    existing_job=detail, context=context, **options)
        if not isinstance(result, dict) or result.get('outcome') != 'completed':
            raise ScanRunError('Scanner did not return a successful finalized result.')
        context.check_cancelled(force=True)
        finalized = db.session.get(ScanJob, detail_id, populate_existing=True)
        if finalized is None or finalized.outcome != 'completed' or finalized.status != 'Completed':
            raise ScanRunError('Scanner did not persist a successful terminal detail.')
        context.heartbeat(99, f'Finished scanning {library.name}')
        return {**result, 'library_uuid': library_uuid, 'folder_path': target.path, 'skipped': False, 'entry_count': entry_count, 'total_size': total_size, 'fingerprint': fingerprint, 'scan_mode': target.mode}
    except JobCancelled as exc:
        db.session.rollback()
        row = db.session.get(ScanJob, detail_id, populate_existing=True)
        if row and row.outcome != 'cancelled':
            finish_scan(detail_id, 'cancelled', f'Scan cancelled. No removals performed. {exc}')
        raise
    except Exception as exc:
        db.session.rollback()
        row = db.session.get(ScanJob, detail_id, populate_existing=True)
        if row and row.outcome not in {'failed', 'partial', 'cancelled'}:
            finish_scan(detail_id, 'partial' if row.folders_success + row.folders_unmatched else 'failed', str(exc))
        raise


@register_task('game.refresh_images')
def game_image_refresh_task(context, payload):
    from sharewarez.models import Game
    from sharewarez.utils.scanning import refresh_images_in_background

    game = db.session.execute(select(Game).where(Game.uuid == payload['game_uuid'])).scalar_one_or_none()
    if game is None:
        return {'skipped': True, 'reason': 'Game was removed'}
    expected_id = payload.get('expected_igdb_id')
    if expected_id is not None and str(game.igdb_id) != str(expected_id):
        return {'skipped': True, 'reason': 'Game identity changed'}
    if not game.igdb_id and not any(identity.provider != 'local' for identity in game.external_identities):
        return {'skipped': True, 'reason': 'Custom game has no artwork provider'}
    context.heartbeat(10, 'Finding and downloading game artwork')
    result = refresh_images_in_background(
        game.uuid, replace_existing=bool(payload.get('replace_existing')),
        expected_igdb_id=expected_id, audit_user_id=payload.get('audit_user_id'),
        refresh_reason=payload.get('refresh_reason', 'background'),
    )
    succeeded, error = result if isinstance(result, tuple) else (bool(result), None)
    if not succeeded:
        raise RuntimeError(error or 'Artwork refresh did not complete')
    context.heartbeat(99, 'Artwork refresh completed')
    return {'game_uuid': game.uuid, 'refreshed': True}


@register_task('library.bulk_metadata_refresh')
def library_bulk_metadata_refresh_task(context, payload):
    """Refresh every game's metadata while reporting aggregate job progress."""
    from sharewarez.models import Game, Library
    from sharewarez.utilities import refresh_game_metadata_and_updates

    library_uuid = payload['library_uuid']
    library = db.session.get(Library, library_uuid)
    if library is None:
        raise ValueError(f'Library not found: {library_uuid}')
    library_name = library.name

    games = db.session.execute(
        select(Game.uuid, Game.name)
        .where(Game.library_uuid == library_uuid)
        .order_by(Game.name)
    ).all()
    total = len(games)
    if total == 0:
        context.heartbeat(99, f'No games found in {library_name}')
        return {
            'library_uuid': library_uuid,
            'library_name': library_name,
            'games_total': 0,
            'games_succeeded': 0,
            'games_failed': 0,
            'failures': [],
        }

    succeeded = 0
    failures: list[dict[str, str]] = []
    for index, (game_uuid, game_name) in enumerate(games, start=1):
        context.check_cancelled()
        context.heartbeat(
            max(1, int(((index - 1) / total) * 98)),
            f'Refreshing {index} of {total}: {game_name}',
        )
        try:
            refresh_game_metadata_and_updates(game_uuid)
            succeeded += 1
        except Exception as exc:
            db.session.rollback()
            current_app.logger.exception(
                '[BULK METADATA REFRESH] Error refreshing game %s', game_uuid
            )
            if len(failures) < 50:
                failures.append({
                    'game_uuid': game_uuid,
                    'game_name': game_name,
                    'error': str(exc)[:500],
                })
        finally:
            db.session.remove()

    failed = total - succeeded
    context.heartbeat(
        99,
        f'Finished {library_name}: {succeeded} refreshed, {failed} failed',
    )
    return {
        'library_uuid': library_uuid,
        'library_name': library_name,
        'games_total': total,
        'games_succeeded': succeeded,
        'games_failed': failed,
        'failures': failures,
    }


@register_task('library.bulk_image_refresh')
def library_bulk_image_refresh_task(context, payload):
    """Refresh every game's artwork while reporting aggregate job progress."""
    from sharewarez.models import Game, Library
    from sharewarez.utils.scanning import refresh_images_in_background

    library_uuid = payload['library_uuid']
    library = db.session.get(Library, library_uuid)
    if library is None:
        raise ValueError(f'Library not found: {library_uuid}')
    library_name = library.name
    games = db.session.execute(
        select(Game.uuid, Game.name)
        .where(Game.library_uuid == library_uuid)
        .order_by(Game.name)
    ).all()
    total = len(games)
    succeeded = 0
    failures: list[dict[str, str]] = []

    for index, (game_uuid, game_name) in enumerate(games, start=1):
        context.check_cancelled()
        context.heartbeat(
            max(1, int(((index - 1) / max(total, 1)) * 98)),
            f'Refreshing images {index} of {total}: {game_name}',
        )
        try:
            refresh_result = refresh_images_in_background(game_uuid)
            if isinstance(refresh_result, tuple):
                refresh_succeeded, refresh_error = refresh_result
            else:
                refresh_succeeded, refresh_error = bool(refresh_result), None
            if refresh_succeeded:
                succeeded += 1
            elif len(failures) < 50:
                failures.append({
                    'game_uuid': game_uuid,
                    'game_name': game_name,
                    'error': refresh_error or 'Image refresh did not complete',
                })
        except Exception as exc:
            db.session.rollback()
            current_app.logger.exception(
                '[BULK IMAGE REFRESH] Error refreshing game %s', game_uuid
            )
            if len(failures) < 50:
                failures.append({
                    'game_uuid': game_uuid,
                    'game_name': game_name,
                    'error': str(exc)[:500],
                })
        finally:
            db.session.remove()

    failed = total - succeeded
    context.heartbeat(
        99,
        f'Finished {library_name}: {succeeded} refreshed, {failed} failed',
    )
    return {
        'library_uuid': library_uuid,
        'library_name': library_name,
        'games_total': total,
        'games_succeeded': succeeded,
        'games_failed': failed,
        'failures': failures,
    }


@register_task('requests.torrent_lookup')
def torrent_request_lookup(context, payload):
    from sharewarez.utils.torrent_requests import execute_lookup
    try:
        return execute_lookup(context, payload)
    except Exception as error:
        db.session.rollback()
        from sharewarez.models import GameRequest
        record = db.session.get(GameRequest, payload['request_id'])
        if record and record.status == 'pending' and record.torrent_lookup_status in {'queued', 'looking_up'}:
            record.torrent_lookup_status = 'skipped' if isinstance(error, JobCancelled) else 'source_error'
            record.torrent_lookup_message = ('Lookup cancelled. Retry to search again.' if isinstance(error, JobCancelled)
                else 'Lookup did not finish. Check the background job for details or retry the request.')
            db.session.commit()
        raise


@register_task('requests.torrent_enrich')
def torrent_request_enrich(context, payload):
    from sharewarez.models import Game
    from sharewarez.utilities import refresh_game_metadata_and_updates
    context.check_cancelled(force=True)
    game = db.session.execute(select(Game).where(Game.uuid == payload['game_uuid'])).scalar_one_or_none()
    if game is None:
        return {'skipped': True}
    identity = next((item for item in game.external_identities if item.canonical), None)
    provider = identity.provider if identity else 'igdb' if game.igdb_id else None
    external_id = identity.external_id if identity else str(game.igdb_id) if game.igdb_id else None
    expected = (payload.get('expected_provider', provider), payload.get('expected_external_id', external_id))
    if (provider, external_id) != expected:
        return {'skipped': True, 'reason': 'Game identity changed'}
    context.heartbeat(10, 'Refreshing requested game metadata')
    if game.igdb_id:
        refresh_game_metadata_and_updates(game.uuid, expected_igdb_id=game.igdb_id)
    else:
        from sharewarez.utils.game_requests import fetch_metadata_game
        from sharewarez.utils.metadata_provenance import merge_provider_metadata
        if identity is None:
            return {'skipped': True}
        snapshot = fetch_metadata_game(identity.provider, identity.external_id)
        if snapshot is None:
            raise RuntimeError('Metadata provider returned no game')
        context.check_cancelled(force=True)
        game = db.session.execute(select(Game).where(Game.uuid == payload['game_uuid']).with_for_update()
                                  .execution_options(populate_existing=True)).scalar_one_or_none()
        if game is None:
            return {'skipped': True}
        db.session.expire(game, ['external_identities'])
        identity = next((item for item in game.external_identities if item.canonical), None)
        if identity is None or (identity.provider, identity.external_id) != expected:
            return {'skipped': True, 'reason': 'Game identity changed'}
        merge_provider_metadata(game, {key: value for key, value in {
            'name': snapshot.get('game_name'), 'summary': snapshot.get('summary'),
            'first_release_date': snapshot.get('first_release_date'), 'rating': snapshot.get('rating'),
            'rating_count': snapshot.get('rating_count'), 'url': snapshot.get('website'),
        }.items() if value is not None}, provider=identity.provider)
        db.session.commit()
    return {'game_uuid': payload['game_uuid']}
