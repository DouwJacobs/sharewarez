import os
from werkzeug.utils import secure_filename
from uuid import uuid4
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, jsonify
from flask_login import login_required, current_user
from sharewarez.forms import EditProfileForm, UserPasswordForm, UserPreferencesForm
from sharewarez.models import ApiToken, User, InviteToken, UserPreference
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sharewarez.utils.functions import square_image
from sharewarez.utils.processors import get_global_settings
from sharewarez.utils.themes import ThemeManager
from sharewarez import cache
from sharewarez import db
from sharewarez.utils.api_tokens import API_TOKEN_SCOPES, create_api_token
from sharewarez.utils.event_logging import log_system_event
from sharewarez.utils.invitations import active_invitation_clause
from sharewarez.utils.user_preferences import get_experience_settings, update_experience_settings
from sharewarez.utils.notification_events import event_catalog, notification_policy, personal_preferences
from datetime import datetime, timezone

settings_bp = Blueprint('settings', __name__)

@settings_bp.context_processor
@cache.cached(timeout=500, key_prefix='global_settings')
def inject_settings():
    """Context processor to inject global settings into templates"""
    return get_global_settings()

@settings_bp.route('/settings_profile_edit', methods=['GET', 'POST'])
@login_required
def settings_profile_edit():
    print("Route: Settings profile edit")
    form = EditProfileForm(obj=current_user)

    if form.validate_on_submit():
        current_user.about = form.about.data.strip() if form.about.data and form.about.data.strip() else None
        file = form.avatar.data
        if file:
            MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB in bytes
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            
            if file_size > MAX_FILE_SIZE:
                flash(f"File size exceeds the {MAX_FILE_SIZE//1024//1024}MB limit.", "error")
                return redirect(url_for('settings.settings_profile_edit'))

            upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'images/avatars_users')
            if not os.path.exists(upload_folder):
                try:
                    os.makedirs(upload_folder, exist_ok=True)
                except Exception as e:
                    print(f"Error creating upload directory: {e}")
                    flash("Error processing request. Please try again.", 'error')
                    return redirect(url_for('settings.settings_profile_edit'))

            old_avatarpath = current_user.avatarpath
            if old_avatarpath and old_avatarpath != 'newstyle/avatar_default.jpg':
                old_thumbnailpath = os.path.splitext(old_avatarpath)[0] + '_thumbnail' + os.path.splitext(old_avatarpath)[1]
            else:
                old_thumbnailpath = None

            filename = secure_filename(file.filename)
            uuid_filename = str(uuid4()) + '.' + filename.rsplit('.', 1)[1].lower()
            image_path = os.path.join(upload_folder, uuid_filename)
            file.save(image_path)

            # Image processing
            from PIL import Image as PILImage

            img = PILImage.open(image_path)
            is_gif = img.format == 'GIF' and 'duration' in img.info

            if is_gif:
                # For GIFs, maintain animation but resize each frame
                frames = []
                try:
                    while True:
                        # Copy the current frame
                        frame = img.copy()
                        # Resize the frame maintaining aspect ratio
                        frame.thumbnail((500, 500), PILImage.LANCZOS)
                        # Add the frame to our list
                        frames.append(frame)
                        # Go to next frame
                        img.seek(img.tell() + 1)
                except EOFError:
                    pass  # We've hit the end of the GIF

                # Save the resized GIF with all frames
                frames[0].save(
                    image_path,
                    save_all=True,
                    append_images=frames[1:],
                    format='GIF',
                    duration=img.info.get('duration', 100),
                    loop=img.info.get('loop', 0)
                )

                # Create thumbnail (first frame only for performance)
                thumbnail = frames[0].copy()
                thumbnail.thumbnail((50, 50), PILImage.LANCZOS)
                thumbnail_path = os.path.splitext(image_path)[0] + '_thumbnail' + os.path.splitext(image_path)[1]
                thumbnail.save(thumbnail_path, 'GIF')

            else:
                # For non-GIF images, use the existing square_image processing
                img = square_image(img, 500)
                img.save(image_path)
                
                # Create thumbnail
                thumbnail = img.copy()
                thumbnail.thumbnail((50, 50), PILImage.LANCZOS)
                thumbnail_path = os.path.splitext(image_path)[0] + '_thumbnail' + os.path.splitext(image_path)[1]
                thumbnail.save(thumbnail_path)

            # Delete old avatar files if they exist
            if old_avatarpath and old_avatarpath != 'newstyle/avatar_default.jpg':
                try:
                    old_avatar_full_path = os.path.join(upload_folder, os.path.basename(old_avatarpath))
                    if os.path.exists(old_avatar_full_path):
                        os.remove(old_avatar_full_path)
                    if old_thumbnailpath:
                        old_thumbnail_full_path = os.path.join(upload_folder, os.path.basename(old_thumbnailpath))
                        if os.path.exists(old_thumbnail_full_path):
                            os.remove(old_thumbnail_full_path)
                except Exception as e:
                    print(f"Error deleting old avatar: {e}")
                    flash("Error deleting old avatar. Please try again.", 'error')

            current_user.avatarpath = 'library/images/avatars_users/' + uuid_filename
        else:
            if not current_user.avatarpath:
                current_user.avatarpath = 'newstyle/avatar_default.jpg'

        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            print(f"Error updating profile: {e}")
            flash('Failed to update profile. Please try again.', 'error')

        return redirect(url_for('settings.settings_profile_view'))

    print("Form validation failed" if request.method == 'POST' else "Settings profile Form rendering")

    for field, errors in form.errors.items():
        for error in errors:
            print(f"Error in field '{getattr(form, field).label.text}': {error}")
            flash(f"Error in field '{getattr(form, field).label.text}': {error}", 'error')

    return render_template('settings/settings_profile_edit.html', form=form, avatarpath=current_user.avatarpath)

@settings_bp.route('/settings_profile_view', methods=['GET'])
@login_required
def settings_profile_view():
    print("Route: Settings profile view")
    unused_invites = db.session.execute(
        select(func.count(InviteToken.id))
        .where(InviteToken.creator_user_id == current_user.user_id)
        .where(active_invitation_clause())
    ).scalar()
    remaining_invites = max(0, current_user.invite_quota - unused_invites)
    
    preferences_form = UserPreferencesForm()
    _populate_preferences_form(preferences_form)
    api_tokens = db.session.execute(
        select(ApiToken)
        .where(ApiToken.user_id == current_user.id)
        .order_by(ApiToken.created_at.desc(), ApiToken.id.desc())
        .limit(20)
    ).scalars().all()

    return render_template('settings/settings_profile_view.html',
                         remaining_invites=remaining_invites,
                         total_invites=current_user.invite_quota,
                         preferences_form=preferences_form,
                         api_tokens=api_tokens,
                         api_token_scopes=API_TOKEN_SCOPES,
                         token_now=datetime.now(timezone.utc))


@settings_bp.route('/settings/api-tokens', methods=['POST'])
@login_required
def create_personal_api_token():
    data = request.get_json(silent=True) or {}
    try:
        expires_days = data.get('expires_days', 90)
        if expires_days == 'never':
            expires_days = None
        elif not isinstance(expires_days, bool):
            expires_days = int(expires_days)
        token, raw_token = create_api_token(
            current_user,
            data.get('name'),
            data.get('scopes'),
            expires_days,
        )
    except (TypeError, ValueError) as error:
        return jsonify({'message': str(error)}), 400

    log_system_event(
        f'User {current_user.id} created API token {token.id}',
        event_type='audit',
        event_level='information',
    )
    return jsonify({
        'message': 'API token created',
        'token': raw_token,
        'record': {
            'id': token.id,
            'name': token.name,
            'prefix': token.prefix,
            'scopes': token.scopes,
            'created_at': token.created_at.isoformat(),
            'expires_at': token.expires_at.isoformat() if token.expires_at else None,
        },
    }), 201


@settings_bp.route('/settings/api-tokens/<int:token_id>/revoke', methods=['POST'])
@login_required
def revoke_personal_api_token(token_id):
    token = db.session.execute(
        select(ApiToken).where(ApiToken.id == token_id, ApiToken.user_id == current_user.id)
    ).scalar_one_or_none()
    if token is None:
        return jsonify({'message': 'API token not found'}), 404
    if token.revoked_at is None:
        token.revoked_at = datetime.now(timezone.utc)
        db.session.commit()
        log_system_event(
            f'User {current_user.id} revoked API token {token.id}',
            event_type='audit',
            event_level='information',
        )
    return jsonify({'message': 'API token revoked'})


def _populate_preferences_form(form):
    """Populate a preferences form from the current user's effective settings."""
    preferences = current_user.preferences
    if preferences:
        form.items_per_page.data = preferences.items_per_page
        form.default_sort.data = preferences.default_sort
        form.default_sort_order.data = preferences.default_sort_order
    experience = get_experience_settings(current_user)
    form.library_view.data = experience['library_view']
    notifications = experience['notifications']
    form.notify_requests.data = notifications['requests']
    form.notify_issues.data = notifications['issues']
    form.notify_downloads.data = notifications['downloads']
    form.notify_games.data = notifications['games']
    form.notify_browser.data = notifications['browser']

    from sharewarez.utils.themes import SITE_DEFAULT_THEME_VALUE
    saved_theme = (preferences.theme if preferences else None) or SITE_DEFAULT_THEME_VALUE
    theme_ids = {value for value, _label in form.theme.choices}
    if saved_theme not in theme_ids:
        installed_themes = ThemeManager(current_app).get_installed_themes()
        saved_theme = next(
            (theme['id'] for theme in installed_themes if theme['name'] == saved_theme),
            SITE_DEFAULT_THEME_VALUE
        )
    form.theme.data = saved_theme

@settings_bp.route('/settings_password', methods=['GET', 'POST'])
@login_required
def account_pw():
    form = UserPasswordForm()
    user = db.session.get(User, current_user.id)

    if form.validate_on_submit():
        try:
            user.set_password(form.password.data)
            db.session.commit()
            flash('Password changed successfully!', 'success')
            print('Password changed successfully for user ID:', current_user.id)
            return redirect(url_for('settings.account_pw'))
        except Exception as e:
            db.session.rollback()
            print('An error occurred while changing the password:', str(e))
            flash('An error occurred. Please try again.', 'error')

    return render_template('settings/settings_password.html', title='Change Password', form=form, user=user)

@settings_bp.route('/settings_panel', methods=['GET', 'POST'])
@login_required
def settings_panel():
    form = UserPreferencesForm()
    
    if request.method == 'POST' and form.validate_on_submit():
        # Serialize settings saves and read the latest preferences before merging edits.
        db.session.execute(
            select(User).where(User.id == current_user.id)
            .options(selectinload(User.preferences))
            .with_for_update()
            .execution_options(populate_existing=True)
        ).scalar_one()
        if not current_user.preferences:
            current_user.preferences = UserPreference(user_id=current_user.id)
        
        current_user.preferences.items_per_page = form.items_per_page.data
        current_user.preferences.default_sort = form.default_sort.data
        current_user.preferences.default_sort_order = form.default_sort_order.data
        from sharewarez.utils.themes import SITE_DEFAULT_THEME_VALUE
        current_user.preferences.theme = None if form.theme.data == SITE_DEFAULT_THEME_VALUE else form.theme.data
        current_experience = get_experience_settings(current_user)
        library_view = getattr(getattr(form, 'library_view', None), 'data', None)
        if library_view not in {'grid', 'compact', 'list'}:
            library_view = current_experience['library_view']
        matrix_mode = request.form.get('notification_matrix')
        matrix_submission = matrix_mode in {'1', '2'}
        preserve_notifications = (
            request.form.get('preferences_scope') in {'profile', 'modal'}
            or matrix_submission
        )

        def notification_value(field_name, default):
            if preserve_notifications:
                return default
            value = getattr(getattr(form, field_name, None), 'data', default)
            return value if isinstance(value, bool) else default

        current_notifications = current_experience['notifications']
        notification_updates = {
            'requests': notification_value('notify_requests', current_notifications['requests']),
            'issues': notification_value('notify_issues', current_notifications['issues']),
            'downloads': notification_value('notify_downloads', current_notifications['downloads']),
            'games': notification_value('notify_games', current_notifications['games']),
            'browser': notification_value('notify_browser', current_notifications['browser']),
        }
        if matrix_submission:
            effective_policy = notification_policy()
            current_matrix = personal_preferences(current_user)
            def matrix_value(event_type, channel, roles):
                current = current_matrix[event_type][channel]
                if current_user.role not in roles or not effective_policy[event_type][channel]:
                    return current

                field = f'notify__{event_type}__{channel}'
                submitted = request.form.get(field) == 'on'
                if matrix_mode == '2':
                    original = request.form.get(f'{field}__original')
                    if original not in {'on', 'off'} or submitted == (original == 'on'):
                        return current
                return submitted

            notification_updates['version'] = 2
            notification_updates['events'] = {
                event_type: {
                    channel: matrix_value(event_type, channel, definition.roles)
                    for channel in ('in_app', 'email', 'push')
                }
                for event_type, definition in event_catalog().items()
            }
        update_experience_settings(
            current_user,
            library_view=library_view,
            notifications=notification_updates,
        )
        
        try:
            db.session.add(current_user.preferences)
            db.session.commit()
            return jsonify({
                'success': True,
                'message': 'Preferences updated successfully!'
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    if request.method == 'GET':
        _populate_preferences_form(form)
        template = 'settings/modal_preferences.html' if request.args.get('modal') == '1' else 'settings/settings_panel.html'
        return render_template(
            template, form=form, title='Preferences',
            notification_events=event_catalog(),
            notification_matrix=personal_preferences(current_user),
            notification_policy=notification_policy(),
            notification_role=current_user.role,
        )
    
    current_app.logger.warning(
        'Preference form validation failed for user %s: %s',
        current_user.id,
        form.errors,
    )
    return jsonify({
        'success': False,
        'message': 'Form validation failed',
        'errors': form.errors
    }), 400
