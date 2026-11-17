# Admin settings implementation evidence

Baseline: `d767977e`, 17 November 2026. The two user-authored plan/inventory
documents were untracked at the start; no other working-tree changes existed.
The inventory and server `SECTION_KEYS` match the reviewed baseline.

The disposable preview is `python -m tests.settings_workspace_preview`, using
an explicitly named empty `*_settings_workspace_test` PostgreSQL database.
It imports no credentials or accounts and starts no background worker.
Before screenshots cover all seven categories and four integrations at 1440 ×
1000 and 390 × 844 in `.validation/settings-before/` (22 images).

Baseline checks:

- `node --test tests/settings_ownership.test.cjs`: 5 passed.
- WSL configured Python, isolated PostgreSQL: `python -m pytest
  tests/test_routes_admin_ext_settings.py tests/test_admin_navigation.py
  tests/test_routes_settings.py -q`: 73 passed.

Further implementation and verification results are appended as each package
is completed. Screenshots and transient test output stay outside commits.
