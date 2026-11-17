# Admin route coverage

Generated from the running Flask URL map on 17 November 2026 using an isolated PostgreSQL fixture.
Source classification is distinct from browser evidence. No requests or production writes are performed.

Invocation: `DATABASE_URL=<isolated-test-url> python scripts/admin_route_inventory.py`.

| Rule | Endpoint | Methods | Response | Template/fragment | Parent owner | Pattern | Package | Desktop/mobile/default/dark/light |
|---|---|---|---|---|---|---|---|---|
| `/add_game_manual` | `games.add_game_manual` | `GET, POST` | `page` | `admin/admin_game_identify.html` | `scan-manager` | `editor` | `A04` | Unverified |
| `/admin` | `site.admin_root` | `GET` | `redirect` | `route response` | `dashboard` | `owner contract` | `A04` | Unverified |
| `/admin/` | `site.admin_root` | `GET` | `redirect` | `route response` | `dashboard` | `owner contract` | `A04` | Unverified |
| `/admin/active-transfers` | `download.active_transfers` | `GET` | `API` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/admin/api/clear_image_queue` | `admin2.clear_image_queue` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/api/collections/games` | `admin2.search_collection_games` | `GET` | `API` | `route response` | `collections` | `owner contract` | `A04` | Unverified |
| `/admin/api/collections/smart-preview` | `admin2.preview_smart_collection` | `POST` | `action` | `route response` | `collections` | `owner contract` | `A04` | Unverified |
| `/admin/api/delete_image/<int:image_id>` | `admin2.delete_image` | `DELETE` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/api/discovery_sections/order` | `admin2.update_section_order` | `POST` | `action` | `route response` | `discovery` | `owner contract` | `A04` | Unverified |
| `/admin/api/discovery_sections/visibility` | `admin2.update_section_visibility` | `POST` | `action` | `route response` | `discovery` | `owner contract` | `A04` | Unverified |
| `/admin/api/download_images` | `admin2.download_images` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/api/fix_image_status` | `admin2.fix_image_status` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/api/image_queue_list` | `admin2.image_queue_list` | `GET` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/api/library/<library_uuid>/refresh_images` | `admin2.bulk_refresh_library_images` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/admin/api/library/<library_uuid>/refresh_metadata` | `admin2.bulk_refresh_library_metadata` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/admin/api/system_logs/clear` | `admin2.clear_system_logs` | `DELETE` | `action` | `route response` | `logs` | `owner contract` | `A07` | Unverified |
| `/admin/api/user/<int:user_id>` | `admin2.manage_user_api` | `DELETE, GET, PUT` | `API` | `route response` | `users` | `owner contract` | `A05` | Unverified |
| `/admin/attract_mode_settings` | `admin2.attract_mode_settings_page` | `GET` | `page` | `admin/attract_mode_settings.html` | `attract-mode` | `editor` | `A06` | Unverified |
| `/admin/attract_mode_settings` | `admin2.save_attract_mode_settings` | `POST` | `action` | `route response` | `attract-mode` | `owner contract` | `A06` | Unverified |
| `/admin/background-jobs` | `admin2.background_jobs` | `GET` | `page` | `admin/admin_background_jobs.html` | `jobs` | `monitor/report` | `A07` | Unverified |
| `/admin/background-jobs/<job_id>/cancel` | `admin2.cancel_background_job` | `POST` | `redirect` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/admin/background-jobs/<job_id>/delete` | `admin2.delete_background_job` | `POST` | `redirect` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/admin/background-jobs/<job_id>/retry` | `admin2.retry_background_job` | `POST` | `redirect` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/admin/background-jobs/clear-failed` | `admin2.clear_failed_background_jobs` | `POST` | `redirect` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/admin/branding` | `admin2.branding` | `GET, POST` | `page` | `admin/admin_branding.html` | `branding` | `editor` | `A06` | Unverified |
| `/admin/collections` | `admin2.collections` | `GET` | `page` | `admin/admin_manage_collections.html` | `collections` | `list workspace` | `A04` | Unverified |
| `/admin/collections/<int:collection_id>/delete` | `admin2.delete_collection` | `POST` | `redirect` | `route response` | `collections` | `owner contract` | `A04` | Unverified |
| `/admin/collections/<int:collection_id>/edit` | `admin2.edit_collection` | `GET, POST` | `page` | `admin/admin_collection_editor.html` | `collections` | `record detail` | `A04` | Unverified |
| `/admin/collections/<int:collection_id>/export` | `admin2.export_collection` | `GET` | `download` | `route response` | `collections` | `owner contract` | `A04` | Unverified |
| `/admin/collections/import` | `admin2.import_collection` | `POST` | `redirect` | `route response` | `collections` | `owner contract` | `A04` | Unverified |
| `/admin/collections/new` | `admin2.add_collection` | `GET, POST` | `page` | `admin/admin_collection_editor.html` | `collections` | `editor` | `A04` | Unverified |
| `/admin/dashboard` | `site.admin_dashboard` | `GET` | `page` | `admin/admin_dashboard.html` | `dashboard` | `monitor/report` | `A04` | Unverified |
| `/admin/discord_help` | `admin2.discord_help` | `GET` | `page` | `admin/admin_manage_discord_readme.html` | `integrations` | `list workspace` | `A03` | Unverified |
| `/admin/discord_notifications` | `admin2.save_discord_notifications` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/discord_settings` | `admin2.discord_settings` | `GET, POST` | `page` | `admin/admin_manage_discord_settings.html` | `integrations` | `editor` | `A03` | Unverified |
| `/admin/discovery_sections` | `admin2.discovery_sections` | `GET` | `page` | `admin/admin_discovery_sections.html` | `discovery` | `list workspace` | `A04` | Unverified |
| `/admin/download-cache` | `download.manage_download_cache` | `GET` | `page` | `admin/admin_download_cache.html` | `download-cache` | `monitor/report` | `A07` | Unverified |
| `/admin/download-cache/cleanup` | `download.run_download_cache_cleanup` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/entries/<archive_id>` | `download.evict_download_archive` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/entries/<archive_id>/cancel` | `download.cancel_download_archive` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/entries/<archive_id>/pin` | `download.pin_download_archive` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/entries/<archive_id>/retry` | `download.retry_download_archive` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/policy` | `download.update_download_cache_policy` | `POST` | `redirect` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-cache/status` | `download.download_cache_status` | `GET` | `API` | `route response` | `download-cache` | `owner contract` | `A07` | Unverified |
| `/admin/download-delivery/status` | `download.delivery_status` | `GET` | `page` | `admin/_delivery_results.html` | `downloads` | `monitor/report` | `A07` | Unverified |
| `/admin/download-priority/<int:request_id>` | `download.update_download_priority` | `POST` | `action` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/admin/download-transfers/<int:transfer_id>/cancel` | `download.cancel_transfer` | `POST` | `action` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/admin/download-transfers/clear` | `download.clear_transfer_history` | `POST` | `action` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/admin/edit_filters` | `admin2.edit_filters` | `GET, POST` | `page` | `admin/admin_manage_filters.html` | `scan-manager` | `list workspace` | `A04` | Unverified |
| `/admin/email-templates` | `admin2.email_templates` | `GET, POST` | `page` | `admin/admin_email_templates.html` | `email-templates` | `list workspace` | `A06` | Unverified |
| `/admin/email-templates/<template_key>/preview` | `admin2.preview_email_template` | `POST` | `action` | `route response` | `email-templates` | `owner contract` | `A06` | Unverified |
| `/admin/email-templates/<template_key>/reset` | `admin2.reset_email_template` | `POST` | `redirect` | `route response` | `email-templates` | `owner contract` | `A06` | Unverified |
| `/admin/extensions` | `admin2.extensions` | `GET` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/game-requests` | `game_requests.admin_requests` | `GET` | `page` | `admin/admin_game_requests.html` | `requests` | `list workspace` | `A05` | Unverified |
| `/admin/game-requests/<int:request_id>` | `game_requests.admin_request_details` | `GET` | `page` | `admin/admin_game_request_details.html` | `requests` | `record detail` | `A05` | Unverified |
| `/admin/game-requests/<int:request_id>` | `game_requests.admin_update_request` | `POST` | `redirect` | `route response` | `requests` | `owner contract` | `A05` | Unverified |
| `/admin/game-requests/<int:request_id>/retry-torrent` | `game_requests.admin_retry_torrent_lookup` | `POST` | `redirect` | `route response` | `requests` | `owner contract` | `A05` | Unverified |
| `/admin/game-requests/<int:request_id>/select-torrent` | `game_requests.admin_select_torrent_source` | `POST` | `redirect` | `route response` | `requests` | `owner contract` | `A05` | Unverified |
| `/admin/help` | `admin2.admin_help` | `GET` | `page` | `admin/admin_help.html` | `guide` | `list workspace` | `A08` | Unverified |
| `/admin/igdb_settings` | `admin2.igdb_settings` | `GET, POST` | `API` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/image_queue` | `admin2.image_queue` | `GET` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/integrations` | `admin2.integrations` | `GET` | `page` | `admin/integrations.html` | `integrations` | `editor` | `A03` | Unverified |
| `/admin/integrations/igdb/save` | `admin2.integrations_igdb_save` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/igdb/test` | `admin2.integrations_igdb_test` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/metadata/save` | `admin2.integrations_metadata_save` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/rawg/test` | `admin2.integrations_rawg_test` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhook-deliveries/<delivery_id>/retry` | `admin2.retry_webhook_delivery` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhooks` | `admin2.create_webhook_endpoint` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhooks/<endpoint_id>` | `admin2.update_webhook_endpoint` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhooks/<endpoint_id>/delete` | `admin2.delete_webhook_endpoint` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhooks/<endpoint_id>/rotate-secret` | `admin2.rotate_webhook_secret` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/integrations/webhooks/<endpoint_id>/test` | `admin2.test_webhook_endpoint` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/invitations` | `admin2.create_invitation` | `POST` | `redirect` | `route response` | `invitations` | `owner contract` | `A05` | Unverified |
| `/admin/invitations/<int:invitation_id>/replace` | `admin2.replace_invitation` | `POST` | `redirect` | `route response` | `invitations` | `owner contract` | `A05` | Unverified |
| `/admin/invitations/<int:invitation_id>/revoke` | `admin2.revoke_invitation` | `POST` | `redirect` | `route response` | `invitations` | `owner contract` | `A05` | Unverified |
| `/admin/issues` | `issues.admin_issues` | `GET` | `page` | `admin/admin_issues.html` | `issues` | `list workspace` | `A05` | Unverified |
| `/admin/issues/<int:issue_id>` | `issues.admin_issue_detail` | `GET` | `page` | `admin/admin_issue_detail.html` | `issues` | `record detail` | `A05` | Unverified |
| `/admin/issues/<int:issue_id>/comments` | `issues.add_admin_comment` | `POST` | `redirect` | `route response` | `issues` | `owner contract` | `A05` | Unverified |
| `/admin/issues/<int:issue_id>/delete` | `issues.delete_issue` | `POST` | `redirect` | `route response` | `issues` | `owner contract` | `A05` | Unverified |
| `/admin/issues/<int:issue_id>/update` | `issues.admin_update_issue` | `POST` | `redirect` | `route response` | `issues` | `owner contract` | `A05` | Unverified |
| `/admin/libraries` | `library.admin_libraries` | `GET` | `page` | `admin/admin_manage_libraries.html` | `libraries` | `list workspace` | `A04` | Unverified |
| `/admin/library/add` | `admin2.add_library` | `GET, POST` | `page` | `admin/admin_manage_library_create.html` | `libraries` | `editor` | `A04` | Unverified |
| `/admin/library/edit/<library_uuid>` | `admin2.edit_library` | `GET, POST` | `page` | `admin/admin_manage_library_create.html` | `libraries` | `editor` | `A04` | Unverified |
| `/admin/manage-downloads` | `download.manage_downloads` | `GET, POST` | `page` | `admin/admin_manage_downloads.html` | `downloads` | `monitor/report` | `A07` | Unverified |
| `/admin/manage_invites` | `admin2.manage_invites` | `GET, POST` | `redirect` | `route response` | `invitations` | `owner contract` | `A05` | Unverified |
| `/admin/new_server_info` | `info.new_server_info` | `GET` | `page` | `admin/new_server_info.html` | `status` | `editor` | `A07` | Unverified |
| `/admin/new_server_settings` | `admin2.new_server_settings` | `GET, POST` | `redirect` | `route response` | `settings` | `owner contract` | `A03` | Unverified |
| `/admin/newsletter` | `admin2.newsletter` | `GET, POST` | `page` | `admin/admin_newsletter.html` | `newsletter` | `editor` | `A06` | Unverified |
| `/admin/newsletter/<int:newsletter_id>` | `admin2.view_newsletter` | `GET` | `page` | `admin/view_newsletter.html` | `newsletter` | `editor` | `A06` | Unverified |
| `/admin/scan-schedules` | `admin2.create_scan_schedule` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/scan-schedules/<schedule_id>/delete` | `admin2.delete_scan_schedule` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/scan-schedules/<schedule_id>/run` | `admin2.run_scan_schedule` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/scan-schedules/<schedule_id>/toggle` | `admin2.toggle_scan_schedule` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/admin/scan_management` | `main.admin_scan_management` | `GET, POST` | `page` | `admin/admin_manage_scanjobs.html` | `scan-manager` | `list workspace` | `A04` | Unverified |
| `/admin/server-status` | `info.server_status` | `GET` | `page` | `admin/new_server_info.html` | `status` | `monitor/report` | `A07` | Unverified |
| `/admin/server_status_page` | `info.admin_server_status` | `GET` | `redirect` | `route response` | `status` | `owner contract` | `A07` | Unverified |
| `/admin/settings` | `admin2.settings` | `GET, POST` | `page` | `admin/new_server_settings.html` | `settings` | `editor` | `A03` | Unverified |
| `/admin/smtp_settings` | `smtp.smtp_settings` | `GET, POST` | `page` | `admin/admin_manage_smtp_settings.html` | `integrations` | `editor` | `A03` | Unverified |
| `/admin/smtp_test` | `smtp.smtp_test` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/statistics` | `download.statistics` | `GET` | `page` | `admin/admin_statistics.html` | `statistics` | `monitor/report` | `A07` | Unverified |
| `/admin/statistics/data` | `download.statistics_data` | `GET` | `API` | `route response` | `statistics` | `owner contract` | `A07` | Unverified |
| `/admin/system_logs` | `admin2.system_logs` | `GET` | `page` | `admin/admin_server_logs.html` | `logs` | `monitor/report` | `A07` | Unverified |
| `/admin/test_discord_webhook` | `admin2.test_discord_webhook` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/test_igdb` | `admin2.test_igdb` | `POST` | `action` | `route response` | `integrations` | `owner contract` | `A03` | Unverified |
| `/admin/themes` | `admin2.manage_themes` | `GET, POST` | `page` | `admin/admin_manage_themes.html` | `themes` | `list workspace` | `A06` | Unverified |
| `/admin/themes/builder` | `admin2.theme_builder` | `GET, POST` | `page` | `admin/admin_theme_builder.html` | `themes` | `editor` | `A06` | Unverified |
| `/admin/themes/builder/<theme_id>` | `admin2.theme_builder` | `GET, POST` | `page` | `admin/admin_theme_builder.html` | `themes` | `editor` | `A06` | Unverified |
| `/admin/themes/default/download` | `admin2.download_default_theme` | `GET` | `download` | `route response` | `themes` | `owner contract` | `A06` | Unverified |
| `/admin/themes/delete/<theme_name>` | `admin2.delete_theme` | `POST` | `redirect` | `route response` | `themes` | `owner contract` | `A06` | Unverified |
| `/admin/themes/readme` | `admin2.theme_readme` | `GET` | `page` | `admin/admin_manage_themes_readme.html` | `themes` | `list workspace` | `A06` | Unverified |
| `/admin/themes/reset` | `admin2.reset_default_themes` | `POST` | `redirect` | `route response` | `themes` | `owner contract` | `A06` | Unverified |
| `/admin/themes/site-default` | `admin2.set_site_default_theme` | `POST` | `redirect` | `route response` | `themes` | `owner contract` | `A06` | Unverified |
| `/admin/torrent-catalogues/test` | `admin2.test_torrent_catalogues` | `POST` | `action` | `route response` | `settings` | `owner contract` | `A03` | Unverified |
| `/admin/torrent-catalogues/upload` | `admin2.uploaded_torrent_catalogue` | `DELETE, POST` | `action` | `route response` | `settings` | `owner contract` | `A03` | Unverified |
| `/admin/users` | `admin2.manage_users` | `GET` | `page` | `admin/admin_manage_users.html` | `users` | `list workspace` | `A05` | Unverified |
| `/admin/whitelist` | `admin2.whitelist` | `GET, POST` | `page` | `admin/admin_manage_whitelist.html` | `whitelist` | `list workspace` | `A05` | Unverified |
| `/admin/whitelist/<int:whitelist_id>` | `admin2.delete_whitelist` | `DELETE` | `action` | `route response` | `whitelist` | `owner contract` | `A05` | Unverified |
| `/api/background-jobs` | `apis.background_jobs` | `GET` | `API` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/api/background-jobs/<job_id>` | `apis.background_job` | `GET` | `API` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/api/background-jobs/<job_id>/cancel` | `apis.cancel_background_job` | `POST` | `action` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/api/background-jobs/<job_id>/retry` | `apis.retry_background_job` | `POST` | `action` | `route response` | `jobs` | `owner contract` | `A07` | Unverified |
| `/api/browse_folders_ss` | `apis.browse_folders_ss` | `GET` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/delete_download/<int:request_id>` | `apis.api_delete_download_request` | `DELETE` | `action` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/api/downloads/bulk` | `apis.bulk_download_actions` | `POST` | `action` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/api/file_types/<string:type_category>` | `apis.manage_file_types` | `DELETE, GET, POST, PUT` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/hltb/bulk-refresh` | `admin2.bulk_refresh_hltb` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/hltb/refresh/<game_uuid>` | `admin2.refresh_game_hltb` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/hltb/stats` | `admin2.get_hltb_statistics` | `GET` | `API` | `route response` | `statistics` | `owner contract` | `A07` | Unverified |
| `/api/library/preview-cropped-image` | `admin2.preview_cropped_image` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/api/move_game_to_library` | `apis.move_game_to_library` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/api/reorder_libraries` | `apis.reorder_libraries` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/api/requests/library-games` | `game_requests.request_library_games` | `GET` | `API` | `route response` | `requests` | `owner contract` | `A05` | Unverified |
| `/api/scan-schedules` | `apis.scan_schedules` | `GET, POST` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/scan-schedules/<schedule_id>` | `apis.scan_schedule` | `DELETE, PATCH` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/scan_jobs_status` | `apis.scan_jobs_status` | `GET` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/api/unmatched_folders` | `apis.unmatched_folders` | `GET` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/cancel_scan_job/<job_id>` | `main.cancel_scan_job` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/check_deletion_progress/<job_id>` | `main.check_deletion_progress` | `GET` | `API` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/check_image_refresh_progress/<game_uuid>` | `main.check_image_refresh_progress` | `GET` | `API` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/clear_all_scan_jobs` | `main.clear_all_scan_jobs` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/clear_unmatched_entry/<folder_id>` | `main.clear_unmatched_entry` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_all_unmatched_folders` | `main.delete_all_unmatched_folders` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_download_request/<int:request_id>` | `download.delete_download_request` | `POST` | `redirect` | `route response` | `downloads` | `owner contract` | `A07` | Unverified |
| `/delete_filter/<int:id>` | `admin2.delete_filter` | `GET` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_folder` | `main.delete_folder` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_full_game` | `main.delete_full_game` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_full_library/<library_uuid>` | `main.delete_full_library` | `POST` | `action` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/delete_game/<string:game_uuid>` | `main.delete_game_route` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_image` | `main.delete_image` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/delete_library_progress/<job_id>` | `main.delete_library_progress` | `GET` | `API` | `route response` | `libraries` | `owner contract` | `A04` | Unverified |
| `/delete_scan_job/<job_id>` | `main.delete_scan_job` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/edit_game_images/<game_uuid>` | `main.edit_game_images` | `GET` | `page` | `games/game_edit_images.html` | `scan-manager` | `record detail` | `A04` | Unverified |
| `/game/<game_uuid>/updates/<int:update_id>/edit` | `games.game_update_edit` | `GET, POST` | `page` | `admin/admin_game_update.html` | `scan-manager` | `record detail` | `A04` | Unverified |
| `/game_edit/<game_uuid>` | `games.game_edit` | `GET, POST` | `page` | `admin/admin_game_identify.html` | `scan-manager` | `record detail` | `A04` | Unverified |
| `/game_edit/<game_uuid>/metadata_conflict/<field>` | `games.resolve_metadata_conflict` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/games/attach-local/<folder_id>` | `games.attach_local_candidate` | `GET, POST` | `page` | `admin/attach_local_candidate.html` | `scan-manager` | `record detail` | `A04` | Unverified |
| `/libraries` | `library.libraries` | `GET` | `page` | `admin/admin_manage_libraries.html` | `libraries` | `list workspace` | `A04` | Unverified |
| `/refresh_game_images/<game_uuid>` | `main.refresh_game_images` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/refresh_game_metadata_updates/<game_uuid>` | `main.refresh_game_metadata_updates` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/restart_scan_job/<job_id>` | `main.restart_scan_job` | `POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/scan_management` | `main.scan_management` | `GET, POST` | `page` | `admin/admin_manage_scanjobs.html` | `scan-manager` | `list workspace` | `A04` | Unverified |
| `/scan_manual_folder` | `main.scan_folder` | `GET, POST` | `redirect` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/set_default_game_image/<game_uuid>` | `main.set_default_game_image` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/toggle_ignore_status/<folder_id>` | `main.toggle_ignore_status` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/update_unmatched_folder_status` | `main.update_unmatched_folder_status` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |
| `/upload_image/<game_uuid>` | `main.upload_image` | `POST` | `action` | `route response` | `scan-manager` | `owner contract` | `A04` | Unverified |

## Variant and modal coverage

New/edit and populated/empty variants, missing-record responses, local query/hash views, library deletion/refresh dialogs, user edit/delete, collection manual/smart modes, webhook editor/secrets, invitation actions, and scan recovery must be exercised with disposable records. API/actions/downloads inherit the listed owner and do not require invented pages.

`admin_game_update.html` is used by `games.game_update_edit` at `/game/<game_uuid>/updates/<int:update_id>/edit` (GET/POST); it remains a supported editor.
