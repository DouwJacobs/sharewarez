"""Dedicated persistent background-job worker process."""

import os
import signal
import time
import threading
from uuid import uuid4

from sqlalchemy import select

from sharewarez import create_app, db
from sharewarez.models import GlobalSettings
from sharewarez.utils.background_jobs import claim_next, execute, recover_stale_jobs, worker_identity
from sharewarez.utils.worker_health import maintain_worker_heartbeat, register_worker, unregister_worker


def maintain_downloads(app, stopping, interval=15):
    """Independent maintenance cannot be delayed by a long scan or cache build."""
    from sharewarez.utils.download_limits import expire_download_requests, mark_stale_transfers
    last_notification_cleanup = 0.0
    while not stopping.is_set():
        with app.app_context():
            try:
                mark_stale_transfers()
                expire_download_requests()
                monotonic_now = time.monotonic()
                if monotonic_now - last_notification_cleanup >= 86400:
                    from sharewarez.utils.notification_events import cleanup_webhook_deliveries
                    cleanup_webhook_deliveries()
                    last_notification_cleanup = monotonic_now
            except Exception:
                db.session.rollback()
                app.logger.exception("Download transfer maintenance failed")
            finally:
                db.session.remove()
        stopping.wait(interval)


def maintain_images(app, stopping, interval=5):
    """Drain queued artwork independently of long-running scans."""
    from sharewarez.utils.game_core import download_pending_images
    from sharewarez.models import Image

    last_image_id = 0
    image_worker_id = f'{worker_identity()}:images'
    while not stopping.is_set():
        with app.app_context():
            try:
                image_job = claim_next(image_worker_id, queue='images')
                if image_job is not None:
                    execute(image_job, image_worker_id)
                    continue
                image_ids = db.session.execute(
                    select(Image.id).where(
                        Image.is_downloaded.is_(False), Image.id > last_image_id,
                    ).order_by(Image.id).limit(50)
                ).scalars().all()
                # Continue past failed downloads so they cannot starve new games.
                if image_ids:
                    last_image_id = image_ids[-1]
                    download_pending_images(
                        batch_size=50, delay_between_downloads=0, app=app,
                        image_ids=image_ids,
                    )
                else:
                    last_image_id = 0
            except Exception:
                db.session.rollback()
                app.logger.exception('Image queue maintenance failed')
            finally:
                db.session.remove()
        stopping.wait(interval)


def maintain_request_lookups(app, stopping, interval=1):
    """A library scan must not block newly requested source-only games."""
    request_worker_id = f'{worker_identity()}:requests'
    while not stopping.is_set():
        claimed = False
        with app.app_context():
            try:
                job = claim_next(request_worker_id, queue='requests')
                if job is not None:
                    claimed = True
                    execute(job, request_worker_id)
            except Exception:
                db.session.rollback()
                app.logger.exception('Torrent request queue failed')
            finally:
                db.session.remove()
        if not claimed:
            stopping.wait(interval)


def run_worker():
    app = create_app()
    worker_id = worker_identity()
    run_id = str(uuid4())
    poll_seconds = max(0.2, float(os.getenv('JOB_POLL_SECONDS', '1')))
    stopping = threading.Event()
    last_schedule_check = 0.0

    def stop(*_args):
        stopping.set()
        from sharewarez.utils.shutdown import request_shutdown
        request_shutdown()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    with app.app_context():
        # This deployment owns exactly one job-worker process. Any job still marked
        # running at process startup belonged to the previous process and is recoverable
        # immediately, including a cancellation requested just before restart.
        recovered = recover_stale_jobs(stale_after_seconds=0)
        from sharewarez.utils.download_cache import reconcile_cache
        reconciliation = reconcile_cache()
        app.logger.info("Background worker %s started; recovered %s job(s)", worker_id, recovered)
        if reconciliation['partials_removed'] or reconciliation['invalidated']:
            app.logger.warning('Download cache reconciled at startup: %s', reconciliation)
        settings = db.session.execute(select(GlobalSettings)).scalars().first()
        configured = int((settings.settings or {}).get('archiveCacheBuildConcurrency', 1)) if settings else 1
        archive_workers = max(1, min(configured, 4))

        def consume_archives(index):
            archive_worker_id = f'{worker_id}:archive:{index}'
            last_cleanup = 0.0
            with app.app_context():
                while not stopping.is_set():
                    monotonic_now = time.monotonic()
                    if index == 0 and monotonic_now - last_cleanup >= 900:
                        try:
                            from sharewarez.utils.download_cache import cleanup_cache
                            cleanup_cache()
                            from sharewarez.utils.torrent_storage import cleanup_unreferenced
                            cleanup_unreferenced()
                        except Exception:
                            app.logger.exception('Automatic download-cache cleanup failed')
                            db.session.rollback()
                        last_cleanup = monotonic_now
                    archive_job = claim_next(archive_worker_id, queue='archive')
                    if archive_job is None:
                        db.session.remove()
                        stopping.wait(poll_seconds)
                        continue
                    execute(archive_job, archive_worker_id)
                    db.session.remove()

        threads = [
            threading.Thread(target=consume_archives, args=(index,), daemon=True)
            for index in range(archive_workers)
        ]
        threads.extend([
            threading.Thread(target=maintain_downloads, args=(app, stopping), name='download-maintenance', daemon=True),
            threading.Thread(target=maintain_images, args=(app, stopping), name='image-maintenance', daemon=True),
            threading.Thread(
                target=maintain_request_lookups, args=(app, stopping), name='torrent-requests', daemon=True,
            ),
            threading.Thread(
                target=maintain_worker_heartbeat, args=(app, stopping, run_id), name='worker-heartbeat', daemon=True,
            ),
        ])
        register_worker(run_id)
        try:
            for thread in threads:
                thread.start()

            while not stopping.is_set():
                monotonic_now = time.monotonic()
                if monotonic_now - last_schedule_check >= 30:
                    from sharewarez.utils.incremental_scanning import dispatch_due_schedules
                    dispatched = dispatch_due_schedules()
                    if dispatched:
                        app.logger.info("Dispatched %s scheduled scan(s)", len(dispatched))
                    last_schedule_check = monotonic_now
                job = claim_next(worker_id, queue='default')
                if job is None:
                    db.session.remove()
                    stopping.wait(poll_seconds)
                    continue
                execute(job, worker_id)
                db.session.remove()
        finally:
            stopping.set()
            db.session.remove()
            try:
                unregister_worker(run_id)
            except Exception:
                db.session.rollback()
                app.logger.exception('Could not remove worker heartbeat during shutdown')
            for thread in threads:
                if thread.ident is not None:
                    thread.join(timeout=5)
            app.logger.info("Background worker %s stopped", worker_id)


if __name__ == '__main__':
    run_worker()
