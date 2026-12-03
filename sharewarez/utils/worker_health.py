"""Database-backed evidence of the job worker process liveness."""

from datetime import timedelta

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert

from sharewarez import db
from sharewarez.models import JobWorkerHeartbeat


HEARTBEAT_INTERVAL = 10
HEARTBEAT_MAX_AGE = timedelta(seconds=45)


def register_worker(run_id):
    statement = insert(JobWorkerHeartbeat).values(id=1, run_id=run_id, heartbeat_at=func.now())
    db.session.execute(statement.on_conflict_do_update(
        index_elements=[JobWorkerHeartbeat.id],
        set_={'run_id': statement.excluded.run_id, 'heartbeat_at': statement.excluded.heartbeat_at},
    ))
    db.session.commit()


def maintain_worker_heartbeat(app, stopping, run_id, interval=HEARTBEAT_INTERVAL):
    while not stopping.wait(interval):
        with app.app_context():
            try:
                db.session.execute(update(JobWorkerHeartbeat).where(
                    JobWorkerHeartbeat.id == 1, JobWorkerHeartbeat.run_id == run_id,
                ).values(heartbeat_at=func.now()))
                db.session.commit()
            except Exception:
                db.session.rollback()
                app.logger.exception('Worker heartbeat update failed')


def unregister_worker(run_id):
    db.session.execute(delete(JobWorkerHeartbeat).where(
        JobWorkerHeartbeat.id == 1, JobWorkerHeartbeat.run_id == run_id,
    ))
    db.session.commit()


def worker_heartbeat_state():
    current = db.session.scalar(select(
        JobWorkerHeartbeat.heartbeat_at >= func.now() - HEARTBEAT_MAX_AGE,
    ).where(JobWorkerHeartbeat.id == 1))
    return current
