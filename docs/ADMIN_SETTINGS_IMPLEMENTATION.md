# Admin implementation evidence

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

## Delivered packages — 18 November 2026

| Package | Result |
| --- | --- |
| A00–A02 | URL-map inventory; shared admin header, rails, navigation ownership, parent breadcrumbs and authenticated root aliases. |
| A03 | Seven flat settings categories; independent save/discard baselines; retained drafts; explicit validation, dependencies, pending operations and URL history. Four service-owned integration panes. |
| A04 | Flat library/collection/Discovery workspaces, keyboard ordering with rollback, grouped editors and scan recovery. The live Image queue pane shares its controller and partial with the retained compatibility template. |
| A05 | Users and inherited policy links; safe modal loading/pending/focus; invitation and whitelist workflows; flat Requests/Issues with independent forms and bounded return filters. Issue errors retain entered values. |
| A06 | Branding, theme installation/builder, Attract mode and email templates; reviewed newsletter sending with exact recipient count, duplicate protection and retained failures; nested guide/detail ownership. |
| A07 | Downloads view selector, cache policy groups, stable job disclosures and eligible actions, retryable logs, truthful dependency diagnostics and accessible chart data tables. |
| A08 | Behavioral browser suites, expanded isolated fixtures, route coverage evidence, full quality gate, ownership/audit documentation, whitespace and canonical asset checks. |

Commits are split by these packages. The user's three untracked planning files
remain outside the implementation commits. No schema change, background worker,
real email delivery or custom-theme rewrite is part of this implementation.

## Automated checks

Configured WSL Python: `/home/douw/.pyenv/versions/sharewarez/bin/python`.

- `PYTHON_BIN=<configured-python> bash scripts/quality-gate.sh --full` passed:
  **2,378 Python tests**, **32 JavaScript checks**, Ruff, the template
  accessibility audit, configured mypy scope, compilation, dependencies,
  migrations, version and Compose validation. Summary:
  `.validation/20261118T052911Z/summary.json`; console:
  `/tmp/admin-quality-completion.log`.
- `TEST_DATABASE_URL=<isolated-baseline-db> python -m pytest
  tests/test_admin_workspace_ui.py -q`: **29 passed**. This repeat also checks
  cache-busted script URLs. The earlier repeat's exact-suffix selector failed
  because `theme_asset` adds a version query; the assertion now accepts it.
- Final `python -m ruff check sharewarez tests scripts` and
  `python scripts/accessibility_audit.py`: passed, **108 templates**.
- Settings state-machine tests cover native validation, retained values,
  dependency locks, pending operations and stale save responses. The full gate
  includes the existing download-live reconciliation and ordering regressions.
- All admin rules and aliases are exercised as a member, including mutations;
  existing route suites retain their anonymous, CSRF and feature checks.

## Browser evidence

Start `TEST_DATABASE_URL=<empty-name-ending-_settings_workspace_test>
python -m tests.settings_workspace_preview`. The fixture refuses other database
names, creates synthetic accounts and records, explicitly stubs `mail.send`,
and starts no worker. Browser suites accept only loopback port 5019.

Set `UI_AUDIT_BASE_URL=http://localhost:5019`, `UI_AUDIT_SCREENSHOTS=<output>`
and `PLAYWRIGHT_MODULE=<installed-playwright-module>`, then run the Node files
directly. Chrome runs headlessly through Playwright because the native browser
control failed to initialize in this environment.

| Suite/mode | Evidence |
| --- | --- |
| `settings_workspace.browser.cjs`, `UI_AUDIT_SKIP_MATRIX=1` | 12 behavioral groups: B01–B18 and B20; actual scoped and stale-tab saves, invalid drafts, uploads, independent service actions, webhook lifecycle and personal settings. `.validation/settings-final/results.json`. |
| `admin_workspace.browser.cjs`, `UI_AUDIT_SKIP_MATRIX=1` | 14 journeys: navigation, ordering/rollback, smart preview/manual save, request/issue workflows, quota zero/inheritance, newsletter review, log failure, chart data/failure, appearance saves and actual empty-library creation/deletion. `.validation/admin-after/matrix.json`. |
| Same suite, `UI_AUDIT_MATRIX_ONLY=1` | 53 route/query/hash views × 3 palettes × 4 widths = **636 layout checks**, zero script errors or geometry failures. `.validation/admin-matrix-final/matrix.json`. |
| Same suite, `UI_AUDIT_ROUTES=<JSON array>` | Sequential theme confirmation of Libraries, Users, request detail, live Image queue, General, Email, Downloads and Jobs: **96 additional cells**. `.validation/admin-theme-confirmation/matrix.json`. |
| `admin_recovery.browser.cjs` | **24 checks**: populated/empty queue, failed retry, five recovery editors, embedded scan panels, aliases, missing records, failed user loading, share-link replacement/revocation, whitelist failure/retry, live job action eligibility and reduced-motion/narrow layout. `.validation/admin-recovery/results.json`. |
| `admin_live.browser.cjs` | Populated cache/activity/link snapshots preserve policy drafts, open evidence, bulk selection and confirmation; legacy integration/settings aliases and disposable theme-edit variant. `.validation/admin-live/results.json`. |

The live suite passed **10 checks**. A final light-palette repeat passed
**32 cells**, followed by **8 targeted cells** for the header color correction.
The fixture now supplies sidebar and legacy text tokens and allows color
transitions to settle before screenshots. Final shell/accessibility regressions
passed **41 tests**. Earlier browser harness attempts with assumed legacy URLs,
a required description omitted, service-worker interception, and an invalid
test email domain were corrected and superseded by the recorded passing runs.

Matrix sizes: 1440×1000, 1024×768, 390×844 and 320×844. Palettes: default,
Ember and injected high-luminance variables. Each cell checks one main H1,
document overflow and visible ordinary-control height (42/44 px with tolerance).
Composite search internals, preview samples and purposeful ordering controls
are excluded from ordinary-control measurements. Full-page captures exist for
1440 and 390; transient screenshots are intentionally untracked.

Visual inspection additionally found and corrected library action wrapping,
user quota alignment, request heading scale, and queue diagnostic wrapping.
The final route matrix distinguishes full theme/viewport evidence from
default/mobile recovery evidence and API/fragment responses.

## Compatibility boundaries and verification limits

- `/admin/image_queue` redirects to Scan manager's Image queue pane; the old
  standalone template is retained without inventing a second destination.
- `admin_game_update.html` is a real update editor and is retained. Background
  job evidence stays in disclosures; no job-detail route was invented.
- Library deletion exposes its existing confirmation, asynchronous job and
  progress protocol. This codebase has no library-delete mode/cancellation API;
  the plan's reference to preserving such controls does not create one.
- Newsletter send evidence uses an explicit in-process mail stub. Provider
  connection failures are controlled responses; no real credentials or external
  delivery services were used. No unsupported delivery success is inferred.
- The high-luminance palette is a fixture, not a newly installed user theme.
  Recovery aliases/editors have default/mobile browser evidence plus route
  regressions; they were not each repeated in every palette.
- Reduced motion and a 720 CSS-pixel layout equivalent to 200% at 1440 pixels
  were checked. Native browser chrome zoom and a screen-reader session remain
  manual checks; native browser control was unavailable. This is explicitly
  distinct from the automated keyboard, labels, headings and template audit.
- Real worker execution, external-provider connectivity and physical source-file
  deletion were not exercised. Existing backend suites cover lifecycle and
  permissions; the disposable library deletion had no source files.

Final acceptance also requires a clean `git diff --check d767977e` and byte
equality for every changed canonical/default installed asset. The completion
record below gives their final results after the last cleanup.

Final cleanup: `git diff --check d767977e` passed. All **40** changed
canonical/installed default-theme pairs match byte for byte; SHA-256 evidence
is `.validation/admin-asset-equality.json`. No custom-theme assets or user-authored
untracked plan documents are included in the implementation commits.
