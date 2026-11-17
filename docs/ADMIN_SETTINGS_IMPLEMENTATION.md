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

## Expanded admin scope (A00)

The user added `ADMIN_AREA_REVAMP_PLAN.md` during implementation. The original
settings commits are retained and become the A03/A06 subpackages. The expanded
inventory classifies 166 admin and admin-only alias rules from the running Flask
URL map, including 113 original `/admin` rules and the two new root aliases.
There are no unclassified owners. `admin_game_update.html` has a real GET/POST
caller and is retained. See `ADMIN_ROUTE_COVERAGE.md`.

The fixture now includes disposable games, libraries, a request, an issue with an
internal note, a manual collection, newsletter history, Discovery rows and a
failed job. Mail is suppressed and no worker runs. Operational baseline captures
are in `.validation/admin-baseline/` (1440 × 1000 and 390 × 844). These captures
follow the initial settings changes and shell implementation; they are not
claimed as screenshots of the original pre-settings source.

First full quality run exercised 2,352 Python tests. Three old UI assertions
failed (split interface partial, flat account sections, explicit Activity link).
They were corrected to reflect the intended contract. This run is not a final
passing quality-gate claim. The subsequent shell/navigation/mobile set passed
38 tests. Final broad verification remains required after the expanded work.
