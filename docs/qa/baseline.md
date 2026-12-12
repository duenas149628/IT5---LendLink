# QA Baseline

* Date: 2026-12-12; time not recorded.
* Commit: e63d833
* Python: 3.15.1
* MySQL: 8.4.3
* pip check: No broken requirements found.
* App startup: Succeeded. Follow-up browser checks reported the landing page and responsive navigation working.
* Database: Local MySQL has no lendlink database (ERROR 1049). Alembic revision unavailable.
* Tests: 602 passed, 3 subtests passed in 173.42s (0:02:53)

## Test output

602 passed, 3 subtests passed in 173.42s (0:02:53)

## Environment notes

The lendlink database was absent. No database was created, imported, or migrated. The three u markers in the pytest progress output have not been explained.



## Follow-up verification



- Branch: `qa/ui-and-manual-testing`, based on `59ca80c` (PR #20 merge into `upstream/main`).

- `python -m flask --app run db current`: blocked; failed with `(1049, "Unknown database 'lendlink'")`. The applied database revision could not be checked.

- `python -m flask --app run db heads`: `7eff00ac6780 (head)`.

- Final test run after UI changes: `602 passed, 3 subtests passed in 130.60s (0:02:10)`.

- Guest homepage: user reported the new landing page displays without the setup placeholder.

- Responsive navigation: user reported the hamburger works at 390 px and the navigation displays normally at 1440 px.

- Screenshots: before-and-after screenshots were not saved as repository files.

- Database-backed borrower and lender workflows remain blocked because the local `lendlink` database is absent.
