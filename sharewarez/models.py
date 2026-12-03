from sharewarez import db
from sqlalchemy import ForeignKey, select, text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.types import TypeDecorator, TEXT
from argon2 import PasswordHasher
from sharewarez.utils.secrets import EncryptedString
from sharewarez.metadata_files import DEFAULT_LOCAL_METADATA_FILENAME
from argon2.exceptions import VerifyMismatchError
import uuid, json
from uuid import uuid4
from datetime import datetime, timedelta, timezone
from enum import Enum as PyEnum
from .platform import LibraryPlatform

ph = PasswordHasher()

class JSONEncodedDict(TypeDecorator):
    impl = TEXT

    def process_bind_param(self, value, dialect):
        if value is not None:
            try:
                return json.dumps(value)
            except (TypeError, ValueError) as e:
                print(f"Error serializing JSON: {e}")
                # Optionally, return None or some default value
                return None
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            try:
                return json.loads(value)
            except (TypeError, ValueError) as e:
                print(f"Error deserializing JSON: {e}")
                # Return a default value to ensure the application can continue
                return {}
        return value

game_genre_association = db.Table('game_genre_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('genre_id', db.Integer, db.ForeignKey('genres.id'), primary_key=True)
)

game_game_mode_association = db.Table('game_game_mode_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('game_mode_id', db.Integer, db.ForeignKey('game_modes.id'), primary_key=True)
)

game_theme_association = db.Table(
    'game_theme_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('theme_id', db.Integer, db.ForeignKey('themes.id'), primary_key=True)
)


game_platform_association = db.Table(
    'game_platform_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('platform_id', db.Integer, db.ForeignKey('platforms.id'), primary_key=True)
)


game_multiplayer_mode_association = db.Table(
    'game_multiplayer_mode_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('multiplayer_mode_id', db.Integer, db.ForeignKey('multiplayer_modes.id'), primary_key=True)
)

game_player_perspective_association = db.Table(
    'game_player_perspective_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('player_perspective_id', db.Integer, db.ForeignKey('player_perspectives.id'), primary_key=True)
)

game_tag_association = db.Table(
    'game_tag_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id', ondelete='CASCADE'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('game_tags.id', ondelete='CASCADE'), primary_key=True)
)

game_developer_association = db.Table(
    'game_developer_association',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('developer_id', db.Integer, db.ForeignKey('developers.id'), primary_key=True)
)



class Category(PyEnum):
    MAIN_GAME = "Main Game"
    DLC_ADDON = "DLC/Add-on"
    EXPANSION = "Expansion"
    BUNDLE = "Bundle"
    STANDALONE_EXPANSION = "Standalone Expansion"
    MOD = "Mod"
    EPISODE = "Episode"
    SEASON = "Season"
    REMAKE = "Remake"
    REMASTER = "Remaster"
    EXPANDED_GAME = "Expanded Game"
    PORT = "Port"
    PACK = "Pack"
    UPDATE = "Update"
    

class Library(db.Model):
    __tablename__ = 'libraries'
    
    uuid = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    name = db.Column(db.String(255), nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    platform = db.Column(db.Enum(LibraryPlatform), nullable=False)
    display_order = db.Column(db.Integer, default=0)
    games = db.relationship('Game', backref='library', lazy=True)
    unmatched_folders = relationship("UnmatchedFolder", backref='library', cascade="all, delete-orphan")



class Status(PyEnum):
    RELEASED = "Released"
    ALPHA = "Alpha"
    BETA = "Beta"
    EARLY_ACCESS = "Early Access"
    OFFLINE = "Offline"
    CANCELLED = "Cancelled"
    
user_favorites = db.Table('user_favorites',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('game_uuid', db.String(36), db.ForeignKey('games.uuid'), primary_key=True),
    db.Column('created_at', db.DateTime, default=lambda: datetime.now(timezone.utc))
)

user_game_status = db.Table('user_game_status',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('game_uuid', db.String(36), db.ForeignKey('games.uuid'), primary_key=True),
    db.Column('status', db.String(20), nullable=False),  # 'unplayed', 'unfinished', 'beaten', 'completed', 'null'
    db.Column('updated_at', db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
)

class Game(db.Model):
    __tablename__ = 'games'

    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(36), default=lambda: str(uuid4()), unique=True, nullable=False)
    igdb_id = db.Column(db.Integer, unique=True, nullable=True)
    favorited_by = db.relationship('User', secondary='user_favorites', back_populates='favorites')
    status_users = db.relationship('User', secondary='user_game_status', back_populates='game_statuses')
    name = db.Column(db.String, nullable=False)
    summary = db.Column(db.Text, nullable=True)
    storyline = db.Column(db.Text, nullable=True)
    updates = db.relationship('GameUpdate', back_populates='game', cascade='all, delete-orphan')
    extras = db.relationship('GameExtra', back_populates='game', cascade='all, delete-orphan')
    aggregated_rating = db.Column(db.Float)
    aggregated_rating_count = db.Column(db.Integer)
    cover = db.Column(db.String)
    first_release_date = db.Column(db.DateTime)
    rating = db.Column(db.Float)
    rating_count = db.Column(db.Integer)
    slug = db.Column(db.String, unique=True)
    status = db.Column(db.Enum(Status))
    category = db.Column(db.Enum(Category))
    total_rating = db.Column(db.Float, default=1.0)
    total_rating_count = db.Column(db.Integer, default=1)
    url_igdb = db.Column(db.String)
    url = db.Column(db.String)
    video_urls = db.Column(db.String, nullable=True)
    full_disk_path = db.Column(db.String, nullable=True)
    date_created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    date_identified = db.Column(db.DateTime, nullable=True)
    steam_url = db.Column(db.String, nullable=True)
    times_downloaded = db.Column(db.Integer, default=0)
    nfo_content = db.Column(db.Text, nullable=True)
    install_instructions = db.Column(db.Text, nullable=True)
    version = db.Column(db.String(100), nullable=True)
    edition_name = db.Column(db.String(255), nullable=True)
    metadata_provenance = db.Column(db.JSON, nullable=False, default=dict)
    metadata_provider_values = db.Column(db.JSON, nullable=False, default=dict)
    external_identities = db.relationship(
        'GameExternalIdentity',
        back_populates='game',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )

    # HowLongToBeat integration fields
    hltb_id = db.Column(db.Integer, nullable=True)
    hltb_main_story = db.Column(db.Float, nullable=True)
    hltb_main_extra = db.Column(db.Float, nullable=True)
    hltb_completionist = db.Column(db.Float, nullable=True)
    hltb_all_styles = db.Column(db.Float, nullable=True)
    hltb_last_updated = db.Column(db.DateTime, nullable=True)
    images = db.relationship("Image", backref="game", lazy='dynamic')
    genres = db.relationship('Genre', secondary=game_genre_association, back_populates='games')
    game_modes = db.relationship("GameMode", secondary=game_game_mode_association, back_populates="games")
    themes = db.relationship("Theme", secondary=game_theme_association, back_populates="games")
    platforms = db.relationship("Platform", secondary=game_platform_association, back_populates="games")
    player_perspectives = db.relationship("PlayerPerspective", secondary=game_player_perspective_association, back_populates="games")
    tags = db.relationship('GameTag', secondary=game_tag_association, back_populates='games')
    developer_id = db.Column(db.Integer, db.ForeignKey('developers.id'), nullable=True)
    developer = db.relationship("Developer", back_populates="games")
    publisher = db.relationship("Publisher", back_populates="games")
    publisher_id = db.Column(db.Integer, db.ForeignKey('publishers.id'), nullable=True)
    download_requests = db.relationship('DownloadRequest', back_populates='game', lazy='dynamic', cascade='delete')
    multiplayer_modes = db.relationship("MultiplayerMode", secondary=game_multiplayer_mode_association, back_populates="games")
    urls = db.relationship('GameURL', cascade='all, delete-orphan')
    file_type = db.Column(db.String, nullable=True)
    library_uuid = db.Column(db.String(36), db.ForeignKey('libraries.uuid'), nullable=False)
    size = db.Column(db.BigInteger, nullable=False, default=0)
    last_updated = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    collection_links = db.relationship(
        'CollectionGame',
        back_populates='game',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )
    relationships = db.relationship(
        'GameRelationship',
        foreign_keys='GameRelationship.game_uuid',
        back_populates='game',
        cascade='all, delete-orphan',
    )
    groups = db.relationship(
        'GameGroup',
        secondary='game_group_memberships',
        back_populates='games',
    )

    def __repr__(self):
        return f"<Game id={self.id}, name={self.name}>"


class GameTorrentSource(db.Model):
    __tablename__ = 'game_torrent_sources'
    __table_args__ = (
        db.UniqueConstraint('game_uuid', 'fingerprint', name='uq_game_torrent_fingerprint'),
        db.CheckConstraint("kind IN ('magnet', 'torrent')", name='ck_torrent_kind'),
        db.CheckConstraint("(kind = 'magnet' AND magnet_uri IS NOT NULL AND storage_key IS NULL) OR "
                           "(kind = 'torrent' AND magnet_uri IS NULL AND storage_key IS NOT NULL)",
                           name='ck_torrent_content'),
        db.CheckConstraint('payload_bytes IS NULL OR payload_bytes >= 0', name='ck_torrent_payload'),
        db.CheckConstraint('length(trim(label)) > 0', name='ck_torrent_label'),
        db.CheckConstraint('info_hash_v1 IS NOT NULL OR info_hash_v2 IS NOT NULL', name='ck_torrent_hash'),
        db.CheckConstraint("kind != 'torrent' OR (file_bytes IS NOT NULL AND file_bytes > 0 AND file_bytes <= 10485760 AND file_sha256 IS NOT NULL)", name='ck_torrent_file'),
    )
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='CASCADE'), nullable=False, index=True)
    kind = db.Column(db.String(10), nullable=False)
    label = db.Column(db.String(160), nullable=False)
    magnet_uri = db.Column(db.Text)
    storage_key = db.Column(db.String(64))
    original_filename = db.Column(db.String(255))
    info_hash_v1 = db.Column(db.String(40), index=True)
    info_hash_v2 = db.Column(db.String(64), index=True)
    fingerprint = db.Column(db.String(64), nullable=False)
    file_sha256 = db.Column(db.String(64))
    file_bytes = db.Column(db.BigInteger)
    payload_bytes = db.Column(db.BigInteger)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    revision = db.Column(db.Integer, default=1, nullable=False)
    game = db.relationship('Game', backref=db.backref('torrent_sources', cascade='all, delete-orphan',
                           order_by=lambda: [GameTorrentSource.created_at, GameTorrentSource.id]))
    __mapper_args__ = {'version_id_col': revision}


class TorrentSourceAccess(db.Model):
    """Issued external-client handoffs; these do not measure torrent progress."""
    __tablename__ = 'torrent_source_accesses'
    __table_args__ = (db.CheckConstraint("action IN ('magnet_handoff', 'torrent_file')", name='ck_torrent_access_action'),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), index=True)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), index=True)
    source_id = db.Column(db.String(36), db.ForeignKey('game_torrent_sources.id', ondelete='SET NULL'), index=True)
    user_name = db.Column(db.String(64), nullable=False)
    game_name = db.Column(db.Text, nullable=False)
    source_label = db.Column(db.String(160), nullable=False)
    action = db.Column(db.String(24), nullable=False)
    file_bytes = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)


class GameExternalIdentity(db.Model):
    __tablename__ = 'game_external_identities'
    __table_args__ = (
        db.UniqueConstraint(
            'provider', 'external_id',
            name='uq_game_external_identity_provider',
        ),
        db.UniqueConstraint(
            'game_uuid', 'provider',
            name='uq_game_external_identity_game_provider',
        ),
        db.Index(
            'uq_game_external_identity_canonical',
            'game_uuid',
            unique=True,
            postgresql_where=text('canonical'),
            sqlite_where=text('canonical'),
        ),
        db.CheckConstraint(
            'provider = lower(provider)',
            name='ck_game_external_identity_provider_lowercase',
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    game_uuid = db.Column(
        db.String(36),
        db.ForeignKey('games.uuid', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    provider = db.Column(db.String(32), nullable=False)
    external_id = db.Column(db.String(255), nullable=False)
    canonical = db.Column(db.Boolean, nullable=False, default=False)
    provider_url = db.Column(db.String(1024), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    game = db.relationship('Game', back_populates='external_identities')


class GameRelationship(db.Model):
    __tablename__ = 'game_relationships'
    __table_args__ = (
        db.UniqueConstraint(
            'game_uuid', 'related_external_id', 'relationship_type', 'provider',
            name='uq_game_relationship_identity',
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='CASCADE'), nullable=False, index=True)
    related_game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True, index=True)
    related_igdb_id = db.Column(db.Integer, nullable=True, index=True)
    related_external_id = db.Column(db.String(255), nullable=False, index=True)
    related_name = db.Column(db.String(255), nullable=False)
    relationship_type = db.Column(db.String(40), nullable=False, index=True)
    provider = db.Column(db.String(32), nullable=False, default='igdb')
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    game = db.relationship('Game', foreign_keys=[game_uuid], back_populates='relationships')
    related_game = db.relationship('Game', foreign_keys=[related_game_uuid])


class GameGroup(db.Model):
    __tablename__ = 'game_groups'
    __table_args__ = (
        db.UniqueConstraint('provider', 'provider_id', 'group_type', name='uq_game_group_identity'),
    )

    id = db.Column(db.Integer, primary_key=True)
    provider = db.Column(db.String(32), nullable=False, default='igdb')
    provider_id = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    group_type = db.Column(db.String(24), nullable=False, index=True)
    games = db.relationship('Game', secondary='game_group_memberships', back_populates='groups')


game_group_memberships = db.Table(
    'game_group_memberships',
    db.Column('game_uuid', db.String(36), db.ForeignKey('games.uuid', ondelete='CASCADE'), primary_key=True),
    db.Column('group_id', db.Integer, db.ForeignKey('game_groups.id', ondelete='CASCADE'), primary_key=True),
)

class GameUpdate(db.Model):
    __tablename__ = 'game_updates'

    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(36), default=lambda: str(uuid4()), unique=True, nullable=False)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid'), nullable=False)
    times_downloaded = db.Column(db.Integer, default=0)
    nfo_content = db.Column(db.Text, nullable=True)
    file_path = db.Column(db.String, nullable=False)
    title = db.Column(db.String(255), nullable=True)
    version = db.Column(db.String(100), nullable=True)
    update_number = db.Column(db.Integer, nullable=True)
    requires_version = db.Column(db.String(100), nullable=True)
    install_instructions = db.Column(db.Text, nullable=True)
    changelog = db.Column(db.Text, nullable=True)
    release_date = db.Column(db.Date, nullable=True)
    is_cumulative = db.Column(db.Boolean, nullable=False, default=False)
    size = db.Column(db.BigInteger, nullable=False, default=0)
    metadata_managed = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    game = db.relationship('Game', back_populates='updates')

    def __repr__(self):
        return f"<GameUpdate id={self.id}, uuid={self.uuid}, game_uuid={self.game_uuid}>"
    
class GameExtra(db.Model):
    __tablename__ = 'game_extras'

    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(36), default=lambda: str(uuid4()), unique=True, nullable=False)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid'), nullable=False)
    times_downloaded = db.Column(db.Integer, default=0)
    nfo_content = db.Column(db.Text, nullable=True)
    file_path = db.Column(db.String, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    game = db.relationship('Game', back_populates='extras')

    def __repr__(self):
        return f"<GameExtra id={self.id}, uuid={self.uuid}, game_uuid={self.game_uuid}>"


class GameURL(db.Model):
    __tablename__ = 'game_urls'

    id = db.Column(db.Integer, primary_key=True)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid'), nullable=False)
    url_type = db.Column(db.String, nullable=False)
    url = db.Column(db.String, nullable=False)

    game = db.relationship('Game', back_populates='urls')

    def __repr__(self):
        return f"<GameURL id={self.id}, game_uuid={self.game_uuid}, url_type={self.url_type}, url={self.url}>"

class Image(db.Model):
    __tablename__ = 'images'

    id = db.Column(db.Integer, primary_key=True)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid'), nullable=False)
    image_type = db.Column(db.String, nullable=False)
    url = db.Column(db.String, nullable=False)
    igdb_image_id = db.Column(db.String, nullable=True)  # IGDB image ID for reference
    download_url = db.Column(db.String, nullable=True)  # Full IGDB URL to download from
    provider = db.Column(db.String(32), nullable=False, default='igdb')
    provider_image_id = db.Column(db.String(255), nullable=True)
    source_url = db.Column(db.String(2048), nullable=True)
    is_downloaded = db.Column(db.Boolean, default=False, nullable=False)  # Download status
    is_default = db.Column(db.Boolean, default=False, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Image id={self.id}, game_uuid={self.game_uuid}, image_type={self.image_type}, url={self.url}, downloaded={self.is_downloaded}>"

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    favorites = db.relationship('Game', secondary='user_favorites', back_populates='favorited_by')
    game_statuses = db.relationship('Game', secondary='user_game_status', back_populates='status_users')
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(64), nullable=False)
    state = db.Column(db.Boolean, default=True)
    about = db.Column(db.String(256), unique=True, nullable=True)
    created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    lastlogin = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    user_id = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid4()))
    avatarpath = db.Column(db.String(256), default='newstyle/avatar_default.jpg')
    is_email_verified = db.Column(db.Boolean, default=False)
    email_verification_token = db.Column(db.String(256), nullable=True)
    password_reset_token = db.Column(db.String(256), nullable=True)
    
    preferences = db.relationship(
        'UserPreference',
        back_populates='user',
        uselist=False,
        cascade='all, delete-orphan'
    )
    token_creation_time = db.Column(db.DateTime(timezone=True), nullable=True)
    invite_quota = db.Column(db.Integer, default=0) 
    can_auto_fulfill_torrent_requests = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    monthly_download_quota_bytes = db.Column(db.BigInteger, nullable=True)
    api_tokens = db.relationship('ApiToken', back_populates='user', cascade='all, delete-orphan')
    notifications = db.relationship(
        'Notification', back_populates='user', cascade='all, delete-orphan'
    )
    
    def set_password(self, password):
        # Now using Argon2 to hash new passwords
        self.password_hash = ph.hash(password)

    def check_password(self, password):
        # Only use Argon2 for password verification
        try:
            return ph.verify(self.password_hash, password)
        except VerifyMismatchError:
            return False
        

    @property
    def is_authenticated(self):
        return bool(self.state)

    @property
    def is_active(self):
        return bool(self.state)

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    @staticmethod
    def is_username_reserved(username):
        """Check if a username is reserved"""
        reserved_names = {'system'}
        return username.lower() in reserved_names

    def __repr__(self):
        return f"<User id={self.id}, name={self.name}, email={self.email}>"


class ApiToken(db.Model):
    __tablename__ = 'api_tokens'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    prefix = db.Column(db.String(16), nullable=False, unique=True, index=True)
    token_hash = db.Column(db.String(64), nullable=False)
    scopes = db.Column(db.JSON, nullable=False, default=list)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    last_used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    revoked_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)

    user = db.relationship('User', back_populates='api_tokens')


class Notification(db.Model):
    __tablename__ = 'notifications'
    __table_args__ = (
        db.UniqueConstraint('user_id', 'dedupe_key', name='uq_notification_user_event'),
    )

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(
        db.String(36),
        db.ForeignKey('notification_events.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
    )
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    event_type = db.Column(db.String(64), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    link_url = db.Column(db.String(1024), nullable=True)
    dedupe_key = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    read_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)

    user = db.relationship('User', back_populates='notifications')
    event = db.relationship('NotificationEvent', back_populates='notifications')


class NotificationEvent(db.Model):
    """Canonical, deduplicated application event used for channel fan-out."""

    __tablename__ = 'notification_events'
    __table_args__ = (
        db.UniqueConstraint('event_type', 'dedupe_key', name='uq_notification_event_key'),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    event_type = db.Column(db.String(64), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    link_url = db.Column(db.String(1024), nullable=True)
    resource_type = db.Column(db.String(64), nullable=True)
    resource_id = db.Column(db.String(255), nullable=True)
    event_data = db.Column(JSONEncodedDict, nullable=False, default=dict)
    dedupe_key = db.Column(db.String(255), nullable=True)
    is_test = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc), index=True,
    )

    notifications = db.relationship('Notification', back_populates='event')
    webhook_deliveries = db.relationship(
        'WebhookDelivery', back_populates='event', cascade='all, delete-orphan'
    )


class WebhookEndpoint(db.Model):
    """Administrator-managed generic outbound webhook destination."""

    __tablename__ = 'webhook_endpoints'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    name = db.Column(db.String(100), nullable=False, unique=True)
    url = db.Column(EncryptedString(), nullable=False)
    signing_secret = db.Column(EncryptedString(), nullable=False)
    subscribed_events = db.Column(JSONEncodedDict, nullable=False, default=list)
    is_enabled = db.Column(db.Boolean, nullable=False, default=True, index=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    deliveries = db.relationship(
        'WebhookDelivery', back_populates='endpoint', cascade='all, delete-orphan'
    )


class WebhookDelivery(db.Model):
    """Immutable webhook payload plus observable delivery state."""

    __tablename__ = 'webhook_deliveries'
    __table_args__ = (
        db.UniqueConstraint('endpoint_id', 'event_id', name='uq_webhook_endpoint_event'),
        db.Index('ix_webhook_deliveries_recent', 'endpoint_id', 'created_at'),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    endpoint_id = db.Column(
        db.String(36), db.ForeignKey('webhook_endpoints.id', ondelete='CASCADE'),
        nullable=False, index=True,
    )
    event_id = db.Column(
        db.String(36), db.ForeignKey('notification_events.id', ondelete='CASCADE'),
        nullable=False, index=True,
    )
    payload = db.Column(JSONEncodedDict, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='queued', index=True)
    attempts = db.Column(db.Integer, nullable=False, default=0)
    response_status = db.Column(db.Integer, nullable=True)
    response_excerpt = db.Column(db.String(2048), nullable=True)
    error_message = db.Column(db.String(2048), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc), index=True,
    )
    delivered_at = db.Column(db.DateTime(timezone=True), nullable=True)

    endpoint = db.relationship('WebhookEndpoint', back_populates='deliveries')
    event = db.relationship('NotificationEvent', back_populates='webhook_deliveries')


class PushSubscription(db.Model):
    __tablename__ = 'push_subscriptions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    endpoint = db.Column(db.String(2048), nullable=False, unique=True)
    p256dh = db.Column(db.String(255), nullable=False)
    auth = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    user = db.relationship('User', foreign_keys=[user_id])


class GameIssue(db.Model):
    __tablename__ = 'game_issues'

    id = db.Column(db.Integer, primary_key=True)
    game_uuid = db.Column(
        db.String(36),
        db.ForeignKey('games.uuid', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    reporter_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    category = db.Column(db.String(32), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(32), nullable=False, default='open', index=True)
    handled_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
    )
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc), index=True,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc), index=True,
    )
    resolved_at = db.Column(db.DateTime(timezone=True), nullable=True)

    game = db.relationship('Game', foreign_keys=[game_uuid])
    reporter = db.relationship('User', foreign_keys=[reporter_id])
    handled_by = db.relationship('User', foreign_keys=[handled_by_user_id])
    comments = db.relationship(
        'GameIssueComment',
        back_populates='issue',
        cascade='all, delete-orphan',
        order_by='GameIssueComment.created_at',
    )

    @property
    def is_closed(self):
        return self.status in {'resolved', 'closed'}


class GameIssueComment(db.Model):
    __tablename__ = 'game_issue_comments'

    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(
        db.Integer,
        db.ForeignKey('game_issues.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    author_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
    )
    body = db.Column(db.Text, nullable=False)
    is_internal = db.Column(db.Boolean, nullable=False, default=False)
    kind = db.Column(db.String(16), nullable=False, default='comment')
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc), index=True,
    )
    edited_at = db.Column(db.DateTime(timezone=True), nullable=True)

    issue = db.relationship('GameIssue', back_populates='comments')
    author = db.relationship('User', foreign_keys=[author_id])


class DownloadRequest(db.Model):
    __tablename__ = 'download_requests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', foreign_keys=[user_id])
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(50), default='pending')
    zip_file_path = db.Column(db.String, nullable=True)
    request_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completion_time = db.Column(db.DateTime, nullable=True)
    download_size = db.Column(db.Float, nullable=False, default=0.0)
    game = db.relationship('Game', foreign_keys=[game_uuid], back_populates='download_requests')
    file_location = db.Column(db.String, nullable=True)
    content_type = db.Column(db.String(20), nullable=False, default='game')
    content_title = db.Column(db.String(255), nullable=True)
    game_update_id = db.Column(db.Integer, db.ForeignKey('game_updates.id', ondelete='SET NULL'), nullable=True)
    game_extra_id = db.Column(db.Integer, db.ForeignKey('game_extras.id', ondelete='SET NULL'), nullable=True)
    game_update = db.relationship('GameUpdate', foreign_keys=[game_update_id])
    game_extra = db.relationship('GameExtra', foreign_keys=[game_extra_id])
    priority = db.Column(db.SmallInteger, nullable=False, default=0)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    archive_id = db.Column(
        db.String(36), db.ForeignKey('download_archives.id', ondelete='SET NULL'),
        nullable=True, index=True,
    )
    delivery_kind = db.Column(db.String(24), nullable=False, default='direct')
    archive = db.relationship('DownloadArchive', foreign_keys=[archive_id])


class DownloadTransfer(db.Model):
    __tablename__ = 'download_transfers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    download_request_id = db.Column(db.Integer, db.ForeignKey('download_requests.id', ondelete='SET NULL'), nullable=True)
    game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True, index=True)
    filename = db.Column(db.String(512), nullable=False)
    reserved_bytes = db.Column(db.BigInteger, nullable=False, default=0)
    bytes_sent = db.Column(db.BigInteger, nullable=False, default=0)
    status = db.Column(db.String(24), nullable=False, default='active', index=True)
    started_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    last_activity_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    ended_at = db.Column(db.DateTime(timezone=True), nullable=True)
    archive_id = db.Column(
        db.String(36), db.ForeignKey('download_archives.id', ondelete='SET NULL'),
        nullable=True, index=True,
    )
    range_start = db.Column(db.BigInteger, nullable=True)
    range_end = db.Column(db.BigInteger, nullable=True)
    http_status = db.Column(db.SmallInteger, nullable=True)
    is_resumed = db.Column(db.Boolean, nullable=False, default=False)

    end_reason = db.Column(db.String(32), nullable=True)
    delivery_kind = db.Column(db.String(24), nullable=True)
    expected_response_bytes = db.Column(db.BigInteger, nullable=True)
    correlation_id = db.Column(db.String(64), nullable=True)
    ended_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    last_progress_at = db.Column(db.DateTime(timezone=True), nullable=True)
    admin_history_hidden_at = db.Column(db.DateTime(timezone=True), nullable=True)

    user = db.relationship('User', foreign_keys=[user_id])
    download_request = db.relationship('DownloadRequest', foreign_keys=[download_request_id])
    game = db.relationship('Game', foreign_keys=[game_uuid])
    archive = db.relationship('DownloadArchive', foreign_keys=[archive_id])

    @property
    def end_reason_label(self):
        from sharewarez.utils.transfer_evidence import reason_label
        return reason_label(self.end_reason)


class DownloadArchive(db.Model):
    """Immutable, application-managed ZIP used for resumable directory delivery."""

    __tablename__ = 'download_archives'
    __table_args__ = (
        db.CheckConstraint('source_bytes >= 0', name='ck_download_archives_source_bytes'),
        db.CheckConstraint('archive_bytes >= 0', name='ck_download_archives_archive_bytes'),
        db.CheckConstraint('bytes_written >= 0', name='ck_download_archives_bytes_written'),
        db.CheckConstraint('file_count >= 0', name='ck_download_archives_file_count'),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    cache_key = db.Column(db.String(64), nullable=False, unique=True, index=True)
    source_path = db.Column(db.Text, nullable=False)
    display_name = db.Column(db.String(512), nullable=False)
    state = db.Column(db.String(24), nullable=False, default='queued', index=True)
    relative_path = db.Column(db.Text, nullable=True)
    source_bytes = db.Column(db.BigInteger, nullable=False, default=0)
    archive_bytes = db.Column(db.BigInteger, nullable=False, default=0)
    file_count = db.Column(db.Integer, nullable=False, default=0)
    bytes_written = db.Column(db.BigInteger, nullable=False, default=0)
    sha256 = db.Column(db.String(64), nullable=True)
    format_version = db.Column(db.Integer, nullable=False, default=1)
    build_job_id = db.Column(
        db.String(36), db.ForeignKey('background_jobs.id', ondelete='SET NULL'), nullable=True,
    )
    failure_code = db.Column(db.String(64), nullable=True)
    failure_message = db.Column(db.String(512), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )
    ready_at = db.Column(db.DateTime(timezone=True), nullable=True)
    last_accessed_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    pinned = db.Column(db.Boolean, nullable=False, default=False)

    build_job = db.relationship('BackgroundJob', foreign_keys=[build_job_id])


class DownloadQueueEntry(db.Model):
    __tablename__ = 'download_queue_entries'

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(36), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    download_request_id = db.Column(db.Integer, db.ForeignKey('download_requests.id', ondelete='CASCADE'), nullable=True, index=True)
    priority = db.Column(db.SmallInteger, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False, index=True)

    user = db.relationship('User', foreign_keys=[user_id])
    download_request = db.relationship('DownloadRequest', foreign_keys=[download_request_id])


class UploadedTorrentCatalogue(db.Model):
    """One administrator-provided snapshot, included in normal database backups."""
    __tablename__ = 'uploaded_torrent_catalogues'
    __table_args__ = (db.CheckConstraint('id = 1', name='ck_uploaded_catalogue_singleton'),)

    id = db.Column(db.Integer, primary_key=True, default=1)
    name = db.Column(db.String(160), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    sha256 = db.Column(db.String(64), nullable=False)
    entry_count = db.Column(db.Integer, nullable=False)
    content = db.deferred(db.Column(db.LargeBinary, nullable=False))
    uploaded_at = db.Column(db.DateTime(timezone=True), nullable=False,
                            default=lambda: datetime.now(timezone.utc))


class GameRequest(db.Model):
    __tablename__ = 'game_requests'
    __table_args__ = (
        db.Index(
            'uq_game_requests_new_game_igdb', 'igdb_id', unique=True,
            postgresql_where=text("request_type = 'new_game'"),
            sqlite_where=text("request_type = 'new_game'"),
        ),
        db.Index(
            'uq_game_requests_new_game_provider',
            'metadata_provider', 'provider_game_id', unique=True,
            postgresql_where=text(
                "request_type = 'new_game' AND metadata_provider IS NOT NULL "
                "AND provider_game_id IS NOT NULL"
            ),
            sqlite_where=text(
                "request_type = 'new_game' AND metadata_provider IS NOT NULL "
                "AND provider_game_id IS NOT NULL"
            ),
        ),
        db.Index(
            'uq_game_requests_active_update', 'source_game_uuid', unique=True,
            postgresql_where=text("request_type = 'update' AND status NOT IN ('fulfilled', 'not_planned', 'cancelled')"),
            sqlite_where=text("request_type = 'update' AND status NOT IN ('fulfilled', 'not_planned', 'cancelled')"),
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    request_type = db.Column(db.String(16), nullable=False, default='new_game', index=True)
    igdb_id = db.Column(db.Integer, nullable=True, index=True)
    parent_igdb_id = db.Column(db.Integer, nullable=True, index=True)
    metadata_provider = db.Column(db.String(32), nullable=True, index=True)
    provider_game_id = db.Column(db.String(255), nullable=True, index=True)
    provider_parent_id = db.Column(db.String(255), nullable=True)
    provider_url = db.Column(db.String(1024), nullable=True)
    provider_attribution = db.Column(db.JSON, nullable=True)
    parent_game_name = db.Column(db.String(255), nullable=True)
    game_name = db.Column(db.String(255), nullable=False)
    edition_name = db.Column(db.String(255), nullable=True)
    cover_url = db.Column(db.String(512), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    platforms = db.Column(JSONEncodedDict, nullable=True)
    first_release_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(32), nullable=False, default='pending', index=True)
    torrent_lookup_status = db.Column(db.String(32), nullable=True)
    torrent_lookup_message = db.Column(db.Text, nullable=True)
    public_response = db.Column(db.Text, nullable=True)
    internal_note = db.Column(db.Text, nullable=True)
    issue_category = db.Column(db.String(32), nullable=True)
    source_game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True)
    fulfilled_game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True)
    handled_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = db.Column(db.DateTime, nullable=True)

    requesters = db.relationship('GameRequestUser', back_populates='game_request', cascade='all, delete-orphan')
    source_game = db.relationship('Game', foreign_keys=[source_game_uuid])
    fulfilled_game = db.relationship('Game', foreign_keys=[fulfilled_game_uuid])
    handled_by = db.relationship('User', foreign_keys=[handled_by_user_id])

    @property
    def formatted_cover_url(self):
        if not self.cover_url:
            return None
        if self.cover_url.startswith(('http://', 'https://', '//')):
            if self.cover_url.startswith('//'):
                return f'https:{self.cover_url}'
            return self.cover_url
        if self.cover_url.startswith('/'):
            return self.cover_url
        return f'/static/library/images/{self.cover_url}'

    @property
    def active_requesters(self):
        return [
            requester for requester in self.requesters
            if requester.withdrawn_at is None and requester.satisfied_at is None
        ]

    @property
    def interested_requesters(self):
        return [
            requester for requester in self.requesters
            if requester.withdrawn_at is None and requester.satisfied_at is None
        ]

    @property
    def satisfied_requesters(self):
        return [
            requester for requester in self.requesters
            if requester.withdrawn_at is None and requester.satisfied_at is not None
        ]


class GameRequestUser(db.Model):
    __tablename__ = 'game_request_users'
    __table_args__ = (db.UniqueConstraint('request_id', 'user_id', name='uq_game_request_user'),)

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('game_requests.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    requester_note = db.Column(db.Text, nullable=True)
    accept_any_edition = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    withdrawn_at = db.Column(db.DateTime, nullable=True)
    satisfied_at = db.Column(db.DateTime, nullable=True)
    satisfied_by_game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True)
    last_notified_status = db.Column(db.String(32), nullable=True)

    game_request = db.relationship('GameRequest', back_populates='requesters')
    user = db.relationship('User', foreign_keys=[user_id])
    satisfied_by_game = db.relationship('Game', foreign_keys=[satisfied_by_game_uuid])


class Whitelist(db.Model):
    __tablename__ = 'whitelist'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)

class ReleaseGroup(db.Model):
    __tablename__ = 'filters'

    id = db.Column(db.Integer, primary_key=True)
    filter_pattern = db.Column(db.String, nullable=True)
    case_sensitive = db.Column(db.String, nullable=True)

    def __repr__(self):
        return f"<ReleaseGroup id={self.id}, filter_pattern={self.filter_pattern}, case_sensitive={self.case_sensitive}>"

class GameMode(db.Model):
    __tablename__ = 'game_modes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_game_mode_association", back_populates="game_modes")

class Theme(db.Model):
    __tablename__ = 'themes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_theme_association", back_populates="themes")

class Genre(db.Model):
    __tablename__ = 'genres'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_genre_association", back_populates="genres")

class GameTag(db.Model):
    __tablename__ = 'game_tags'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    games = db.relationship('Game', secondary=game_tag_association, back_populates='tags')

class Developer(db.Model):
    __tablename__ = 'developers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True)
    games = db.relationship("Game", back_populates="developer")

class Publisher(db.Model):
    __tablename__ = 'publishers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True)
    games = db.relationship("Game", back_populates="publisher")

class Platform(db.Model):
    __tablename__ = 'platforms'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_platform_association", back_populates="platforms")

class PlayerPerspective(db.Model):
    __tablename__ = 'player_perspectives'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_player_perspective_association", back_populates="player_perspectives")

class MultiplayerMode(db.Model):
    __tablename__ = 'multiplayer_modes'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    games = db.relationship("Game", secondary="game_multiplayer_mode_association", back_populates="multiplayer_modes")

class Newsletter(db.Model):
    __tablename__ = 'newsletters'
    
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    sent_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    recipient_count = db.Column(db.Integer, default=0)
    recipients = db.Column(JSON)
    status = db.Column(db.String(20), default='pending')  # pending, sent, failed
    error_message = db.Column(db.Text, nullable=True)
    
    sender = db.relationship('User', backref='sent_newsletters')

def genre_choices():
    return db.session.execute(select(Genre)).scalars().all()

def game_mode_choices():
    return db.session.execute(select(GameMode)).scalars().all()

def theme_choices():
    return db.session.execute(select(Theme)).scalars().all()

def platform_choices():
    return db.session.execute(select(Platform)).scalars().all()

def player_perspective_choices():
    return db.session.execute(select(PlayerPerspective)).scalars().all()

def developer_choices():
    return db.session.execute(select(Developer)).scalars().all()

def publisher_choices():
    return db.session.execute(select(Publisher)).scalars().all()




class ScanJob(db.Model):
    __tablename__ = 'scan_jobs'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    folders = db.Column(JSONEncodedDict)
    content_type = db.Column(db.Enum('Games', name='content_type_enum'))
    schedule = db.Column(db.Enum('8_hours', '24_hours', '48_hours', name='schedule_enum'))
    is_enabled = db.Column(db.Boolean, default=True)
    status = db.Column(db.Enum('Scheduled', 'Running', 'Stopping', 'Completed', 'Failed', 'Cancelled', name='status_enum'))
    last_run = db.Column(db.DateTime, nullable=True)
    next_run = db.Column(db.DateTime, nullable=True)
    error_message = db.Column(db.Text)
    total_folders = db.Column(db.Integer, default=0)
    folders_success = db.Column(db.Integer, default=0)
    folders_failed = db.Column(db.Integer, default=0)
    library_uuid = db.Column(db.String(36), db.ForeignKey('libraries.uuid'), nullable=True)
    library = db.relationship('Library', backref=db.backref('scan_jobs', lazy=True))
    removed_count = db.Column(db.Integer, default=0)
    scan_folder = db.Column(db.String(512), nullable=True)
    setting_remove = db.Column(db.Boolean, default=False)
    setting_filefolder = db.Column(db.Boolean, default=False)
    setting_download_missing_images = db.Column(db.Boolean, default=False)
    setting_force_updates_extras = db.Column(db.Boolean, default=False)
    current_processing = db.Column(db.String(255), nullable=True)  # "Processing: Game Name (450/1000)"
    last_progress_update = db.Column(db.DateTime, nullable=True)
    outcome = db.Column(db.String(20), nullable=True)
    folders_unmatched = db.Column(db.Integer, nullable=False, default=0, server_default='0')
    scan_options = db.Column(JSONEncodedDict, nullable=True)
    background_job_id = db.Column(db.String(36), db.ForeignKey('background_jobs.id', ondelete='SET NULL'), nullable=True, index=True)
    replacement_job_id = db.Column(db.String(36), db.ForeignKey('background_jobs.id', ondelete='SET NULL'), nullable=True)


class JobWorkerHeartbeat(db.Model):
    __tablename__ = 'job_worker_heartbeat'
    __table_args__ = (db.CheckConstraint('id = 1', name='ck_job_worker_heartbeat_singleton'),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=False)
    run_id = db.Column(db.String(36), nullable=False)
    heartbeat_at = db.Column(db.DateTime(timezone=True), nullable=False)


class BackgroundJob(db.Model):
    """Persistent unit of work executed by the dedicated job worker."""

    __tablename__ = 'background_jobs'
    __table_args__ = (
        db.Index('ix_background_jobs_claim', 'status', 'available_at', 'created_at'),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_name = db.Column(db.String(100), nullable=False)
    queue = db.Column(db.String(50), nullable=False, default='default')
    status = db.Column(db.String(20), nullable=False, default='queued')
    payload = db.Column(JSONEncodedDict, nullable=False, default=dict)
    result = db.Column(JSONEncodedDict, nullable=True)
    progress = db.Column(db.Integer, nullable=False, default=0)
    progress_message = db.Column(db.String(255), nullable=True)
    attempts = db.Column(db.Integer, nullable=False, default=0)
    max_attempts = db.Column(db.Integer, nullable=False, default=3)
    available_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    started_at = db.Column(db.DateTime(timezone=True), nullable=True)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    heartbeat_at = db.Column(db.DateTime(timezone=True), nullable=True)
    locked_by = db.Column(db.String(100), nullable=True)
    cancel_requested = db.Column(db.Boolean, nullable=False, default=False)
    error_message = db.Column(db.Text, nullable=True)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_by = db.relationship('User')


class LibraryScanState(db.Model):
    """Last successful filesystem fingerprint for an incremental scan target."""

    __tablename__ = 'library_scan_states'
    __table_args__ = (
        db.UniqueConstraint('library_uuid', 'folder_path', 'scan_mode', name='uq_library_scan_state_target'),
    )

    id = db.Column(db.Integer, primary_key=True)
    library_uuid = db.Column(db.String(36), db.ForeignKey('libraries.uuid', ondelete='CASCADE'), nullable=False)
    folder_path = db.Column(db.String(1024), nullable=False)
    scan_mode = db.Column(db.String(20), nullable=False, default='folders')
    fingerprint = db.Column(db.String(64), nullable=False)
    entry_count = db.Column(db.Integer, nullable=False, default=0)
    total_size = db.Column(db.BigInteger, nullable=False, default=0)
    scanned_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    library = db.relationship('Library')


class LibraryScanSchedule(db.Model):
    """Recurring incremental scan definition dispatched by the job worker."""

    __tablename__ = 'library_scan_schedules'
    __table_args__ = (
        db.Index('ix_library_scan_schedules_due', 'is_enabled', 'next_run'),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    library_uuid = db.Column(db.String(36), db.ForeignKey('libraries.uuid', ondelete='CASCADE'), nullable=False)
    folder_path = db.Column(db.String(1024), nullable=False)
    scan_mode = db.Column(db.String(20), nullable=False, default='folders')
    interval_minutes = db.Column(db.Integer, nullable=False, default=1440)
    options = db.Column(JSONEncodedDict, nullable=False, default=dict)
    is_enabled = db.Column(db.Boolean, nullable=False, default=True)
    next_run = db.Column(db.DateTime(timezone=True), nullable=False)
    last_run = db.Column(db.DateTime(timezone=True), nullable=True)
    last_job_id = db.Column(db.String(36), db.ForeignKey('background_jobs.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    library = db.relationship('Library')
    last_job = db.relationship('BackgroundJob')

class UnmatchedFolder(db.Model):
    __tablename__ = 'unmatched_folders'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    library_uuid = db.Column(db.String(36), ForeignKey('libraries.uuid', ondelete="CASCADE"), nullable=True)
    scan_job_id = db.Column(db.String(36), db.ForeignKey('scan_jobs.id'))
    folder_path = db.Column(db.String)
    candidate_game_uuid = db.Column(db.String(36), db.ForeignKey('games.uuid', ondelete='SET NULL'), nullable=True)
    failed_time = db.Column(db.DateTime)
    content_type = db.Column(db.Enum('Games', name='unmatched_folder_content_type_enum'))
    status = db.Column(db.Enum('Pending', 'Ignore', 'Duplicate', 'Unmatched', name='unmatched_folder_status_enum'))


class UserPreference(db.Model):
    __tablename__ = 'user_preferences'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False
    )
    items_per_page = db.Column(db.Integer, default=20)
    default_sort = db.Column(db.String(50), default='name')
    default_sort_order = db.Column(db.String(4), default='asc')
    theme = db.Column(db.String(50), default='default')
    saved_searches = db.Column(JSONEncodedDict, nullable=False, default=list)
    sidebar_collapsed = db.Column(db.Boolean, nullable=False, default=False)
    experience_settings = db.Column(JSONEncodedDict, nullable=False, default=dict)
    
    user = db.relationship('User', back_populates='preferences')

class GlobalSettings(db.Model):
    __tablename__ = 'global_settings'

    id = db.Column(db.Integer, primary_key=True)
    settings = db.Column(JSONEncodedDict)  # Store all settings in a single JSON-encoded column
    last_updated = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    discord_webhook_url = db.Column(EncryptedString(), nullable=True)
    # SMTP Settings
    smtp_server = db.Column(db.String(255), nullable=True)
    smtp_port = db.Column(db.Integer, nullable=True)
    smtp_username = db.Column(db.String(255), nullable=True)
    smtp_password = db.Column(EncryptedString(), nullable=True)
    smtp_use_tls = db.Column(db.Boolean, default=True)
    smtp_default_sender = db.Column(db.String(255), nullable=True)
    smtp_last_tested = db.Column(db.DateTime, nullable=True)
    smtp_enabled = db.Column(db.Boolean, default=False)
    vapid_private_key = db.Column(EncryptedString(), nullable=True)
    vapid_public_key = db.Column(db.String(255), nullable=True)
    discord_bot_name = db.Column(db.String(100), nullable=True)
    discord_bot_avatar_url = db.Column(db.String(512), nullable=True)
    enable_delete_game_on_disk = db.Column(db.Boolean, default=True)
    # IGDB Settings
    igdb_client_id = db.Column(db.String(255), nullable=True)
    igdb_client_secret = db.Column(EncryptedString(), nullable=True)
    igdb_last_tested = db.Column(db.DateTime, nullable=True)
    rawg_api_key = db.Column(EncryptedString(), nullable=True)
    rawg_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        server_default=text('false'),
    )
    rawg_last_tested = db.Column(db.DateTime, nullable=True)
    metadata_provider_order = db.Column(
        db.JSON,
        nullable=False,
        default=lambda: ['igdb'],
        server_default=text("'[\"igdb\"]'::json"),
    )
    enable_game_updates = db.Column(db.Boolean, default=False)
    update_folder_name = db.Column(db.String(255), default='updates')
    enable_game_extras = db.Column(db.Boolean, default=False)
    extras_folder_name = db.Column(db.String(255), default='extras')
    discord_notify_new_games = db.Column(db.Boolean, default=False)
    discord_notify_game_updates = db.Column(db.Boolean, default=False)
    discord_notify_game_extras = db.Column(db.Boolean, default=False)
    discord_notify_downloads = db.Column(db.Boolean, default=False)
    discord_notify_manual_trigger = db.Column(db.Boolean, default=False)
    site_url = db.Column(db.String(255), default='http://127.0.0.1')
    # Image Download Settings
    use_turbo_image_downloads = db.Column(db.Boolean, default=True)
    turbo_download_threads = db.Column(db.Integer, default=8)
    turbo_download_batch_size = db.Column(db.Integer, default=200)
    # Scan Thread Settings  
    scan_thread_count = db.Column(db.Integer, default=4)
    # Setup State Tracking
    setup_in_progress = db.Column(db.Boolean, default=False)
    setup_current_step = db.Column(db.Integer, default=1)
    setup_completed = db.Column(db.Boolean, default=False)
    # Attract Mode Settings
    attract_mode_enabled = db.Column(db.Boolean, default=False)
    attract_mode_idle_timeout = db.Column(db.Integer, default=60)  # seconds, range 10-300
    attract_mode_settings = db.Column(JSONEncodedDict)  # JSON: filters, autoplay settings
    # HowLongToBeat Settings
    enable_hltb_integration = db.Column(db.Boolean, default=True)
    hltb_rate_limit_delay = db.Column(db.Float, default=2.0)  # seconds between HLTB requests
    # Local Metadata Settings
    use_local_metadata = db.Column(db.Boolean, default=False)
    write_local_metadata = db.Column(db.Boolean, default=False)
    use_local_images = db.Column(db.Boolean, default=False)
    local_metadata_filename = db.Column(
        db.String(50), default=DEFAULT_LOCAL_METADATA_FILENAME
    )

    def __repr__(self):
        return f'<GlobalSettings id={self.id}, last_updated={self.last_updated}>'


class SystemEmailTemplate(db.Model):
    __tablename__ = 'system_email_templates'

    template_key = db.Column(db.String(64), primary_key=True)
    subject_template = db.Column(db.String(255), nullable=False)
    html_template = db.Column(db.Text, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    updated_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    updated_by = db.relationship('User', foreign_keys=[updated_by_user_id])

class DiscoverySection(db.Model):
    __tablename__ = 'discovery_sections'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    identifier = db.Column(db.String(50), unique=True, nullable=False)
    is_visible = db.Column(db.Boolean, default=True)
    display_order = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f"<DiscoverySection {self.name}>"


class Collection(db.Model):
    __tablename__ = 'collections'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    artwork_url = db.Column(db.String(1024), nullable=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('collections.id', ondelete='SET NULL'), nullable=True, index=True)
    visibility = db.Column(db.String(10), nullable=False, default='shared', index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    show_on_discover = db.Column(db.Boolean, nullable=False, default=False, index=True)
    is_featured = db.Column(db.Boolean, nullable=False, default=False, index=True)
    featured_artwork_preference = db.Column(
        db.String(20), nullable=False, default='with_logo'
    )
    display_order = db.Column(db.Integer, nullable=False, default=0)
    is_smart = db.Column(db.Boolean, nullable=False, default=False, index=True)
    smart_rules = db.Column(JSONEncodedDict, nullable=True)
    smart_sort = db.Column(db.String(30), nullable=False, default='name')
    smart_sort_order = db.Column(db.String(4), nullable=False, default='asc')
    smart_limit = db.Column(db.Integer, nullable=False, default=24)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    game_links = db.relationship(
        'CollectionGame',
        back_populates='collection',
        cascade='all, delete-orphan',
        passive_deletes=True,
        order_by='CollectionGame.display_order',
    )
    parent = db.relationship('Collection', remote_side=[id], back_populates='children')
    children = db.relationship('Collection', back_populates='parent', order_by='Collection.display_order', passive_deletes=True)
    owner = db.relationship('User', foreign_keys=[owner_id])

    @property
    def games(self):
        if self.is_smart:
            from sharewarez.utils.collections import evaluate_smart_collection
            return evaluate_smart_collection(self)
        return [link.game for link in self.game_links]

    def __repr__(self):
        return f"<Collection {self.name}>"


class CollectionGame(db.Model):
    __tablename__ = 'collection_games'
    __table_args__ = (
        db.Index('idx_collection_games_order', 'collection_id', 'display_order'),
        db.Index('idx_collection_games_game', 'game_uuid'),
    )

    collection_id = db.Column(
        db.Integer,
        db.ForeignKey('collections.id', ondelete='CASCADE'),
        primary_key=True,
    )
    game_uuid = db.Column(
        db.String(36),
        db.ForeignKey('games.uuid', ondelete='CASCADE'),
        primary_key=True,
    )
    display_order = db.Column(db.Integer, nullable=False, default=0)
    added_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    collection = db.relationship('Collection', back_populates='game_links')
    game = db.relationship('Game', back_populates='collection_links')


class InviteToken(db.Model):
    __tablename__ = 'invite_tokens'

    id = db.Column(db.Integer, primary_key=True)
    token_digest = db.Column(db.String(64), nullable=False, unique=True, index=True)
    creator_user_id = db.Column(db.String(36), db.ForeignKey('users.user_id'), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = db.Column(
        db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc) + timedelta(days=7), nullable=False,
    )
    used = db.Column(db.Boolean, default=False, nullable=False)
    recipient_email = db.Column(db.String(120), nullable=True)
    used_by = db.Column(db.String(36), db.ForeignKey('users.user_id'), nullable=True)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    revoked_at = db.Column(db.DateTime(timezone=True), nullable=True)
    revoked_by_user_id = db.Column(
        db.String(36),
        db.ForeignKey('users.user_id', ondelete='SET NULL'),
        nullable=True,
    )

    creator = db.relationship('User', foreign_keys=[creator_user_id], backref='created_invites')
    used_by_user = db.relationship('User', foreign_keys=[used_by], backref='used_invites')
    revoked_by_user = db.relationship('User', foreign_keys=[revoked_by_user_id])

    def __repr__(self):
        return f'<InviteToken {self.id}, Creator: {self.creator_user_id}, Expires: {self.expires_at}, Used: {self.used}>'


class UserAttractModeSettings(db.Model):
    __tablename__ = 'user_attract_mode_settings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.user_id'), nullable=False, unique=True)
    has_customized = db.Column(db.Boolean, default=False)
    filter_settings = db.Column(JSONEncodedDict)  # JSON: platform, genres, themes, date_range
    autoplay_settings = db.Column(JSONEncodedDict)  # JSON: enabled, skipFirst, skipAfter
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship('User', backref=db.backref('attract_mode_settings', uselist=False, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<UserAttractModeSettings user_id={self.user_id}, customized={self.has_customized}>'


class AllowedFileType(db.Model):
    __tablename__ = 'allowed_file_types'
    
    id = db.Column(db.Integer, primary_key=True)
    value = db.Column(db.String(10), unique=True, nullable=False)

    def __repr__(self):
        return f'<AllowedFileType {self.value}>'

class IgnoredFileType(db.Model):
    __tablename__ = 'ignored_file_types'
    
    id = db.Column(db.Integer, primary_key=True)
    value = db.Column(db.String(10), unique=True, nullable=False)

    def __repr__(self):
        return f'<IgnoredFileType {self.value}>'

class SystemEvents(db.Model):
    __tablename__ = 'system_events'
    
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(32), default='log')
    event_text = db.Column(db.String(256), nullable=False)
    event_level = db.Column(db.String(32), default='information')
    audit_user = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = db.relationship('User', backref='system_events')

    def __repr__(self):
        return f"<SystemEvent {self.event_type}: {self.event_text}>"


# Helper function for game completion status
def get_status_info(status):
    """
    Returns icon and color information for game completion status

    Args:
        status: str - One of 'unplayed', 'unfinished', 'beaten', 'completed', 'null', or None

    Returns:
        dict with 'icon', 'color', 'label' keys
    """
    status_map = {
        'unplayed': {
            'icon': 'fa-box',
            'color': '#808080',  # gray
            'label': 'Unplayed'
        },
        'unfinished': {
            'icon': 'fa-gamepad',
            'color': '#4A90E2',  # blue
            'label': 'Unfinished'
        },
        'beaten': {
            'icon': 'fa-flag-checkered',
            'color': '#50C878',  # green
            'label': 'Beaten'
        },
        'completed': {
            'icon': 'fa-trophy',
            'color': '#FFD700',  # gold
            'label': 'Completed'
        },
        'null': {
            'icon': 'fa-ban',
            'color': '#DC3545',  # red
            'label': "Won't Play"
        }
    }

    # Return empty icon for no status
    if not status:
        return {
            'icon': 'fa-circle',
            'color': '#808080',
            'label': 'No Status',
            'empty': True
        }

    return status_map.get(status, status_map['unplayed'])
