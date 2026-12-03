"""Preserve authorization instants and expose a durable worker heartbeat."""

import os

from alembic import op
import sqlalchemy as sa


revision = '20261203_40'
down_revision = '20261117_39'
branch_labels = None
depends_on = None

AUTH_TIMESTAMPS = {
    'users': ('token_creation_time',),
    'invite_tokens': ('created_at', 'expires_at', 'used_at'),
}


def _convert_auth_timestamps(*, aware):
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    zone_expression = "current_setting('TimeZone')"
    previous_write_zone = os.getenv('GAMELIBRARY_LEGACY_AUTH_TIMEZONE')
    if previous_write_zone:
        # Pass the operator's timezone as data without changing the session clock.
        connection.execute(
            sa.text("SELECT timezone(:zone, now()), set_config('gamelibrary.legacy_auth_timezone', :zone, true)"),
            {'zone': previous_write_zone},
        )
        zone_expression = "current_setting('gamelibrary.legacy_auth_timezone')"

    for table, names in AUTH_TIMESTAMPS.items():
        columns = {column['name']: column for column in inspector.get_columns(table)}
        for name in names:
            column = columns[name]
            if column['type'].timezone == aware:
                continue
            op.alter_column(
                table, name,
                existing_type=column['type'],
                existing_nullable=column['nullable'],
                type_=sa.DateTime(timezone=aware),
                postgresql_using=f'{name} AT TIME ZONE {zone_expression}',
            )


def upgrade():
    _convert_auth_timestamps(aware=True)
    if not sa.inspect(op.get_bind()).has_table('job_worker_heartbeat'):
        op.create_table(
            'job_worker_heartbeat',
            sa.Column('id', sa.Integer(), primary_key=True, autoincrement=False),
            sa.Column('run_id', sa.String(36), nullable=False),
            sa.Column('heartbeat_at', sa.DateTime(timezone=True), nullable=False),
            sa.CheckConstraint('id = 1', name='ck_job_worker_heartbeat_singleton'),
        )


def downgrade():
    op.drop_table('job_worker_heartbeat')
    _convert_auth_timestamps(aware=False)
