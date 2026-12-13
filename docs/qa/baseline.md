# QA baseline

## Dashboard and authentication update

On 13 December 2026 the full local suite passed on the code committed as `e3f6abc`. Running `python -m pytest -q` produced 642 passes and 3 passing subtests in 149.77 seconds. The screenshots and console log below belong to the earlier run. The updated public homepage uses role cards, and administrators sign in at `/admin/login`.

## Earlier browser verification

On 13 December 2026, 07:44–07:48 PHT, Codex tested main at `3a86a1b287cb94fe105b58df4c0ffc720a0625d1` (PR #23). The working tree was clean at the start. GitHub main matched the local commit during verification.

### Results

- Windows, Python 3.13.17 in .venv. `python -m pip check` found no broken requirements.
- `python -m pytest -q` completed with exit code 0. [Full console output](pytest.txt)
- MySQL 8.4.3 responded. Both `python -m flask --app run db current` and `python -m flask --app run db heads` reported `9a41c7e2d5b8 (head)`. This resolves the missing database concern from the December 11 baseline on this machine.
- Flask started locally with CSRF enabled. The browser run used a fresh in-memory SQLite schema created from the models, one seeded admin and two UI registrations. MySQL checks were read-only.
- Headless Brave 159.1.101.63 at 1280 and 390 CSS pixels. All 16 [checklist scenarios](../manual-testing.md) passed with 25 screenshots. Both [logged defects](bug-log.md) passed retesting.

### Scope

The browser run covered the primary loan lifecycle through partial repayment. It did not exercise every alternate branch, physical devices, other browsers or a full MySQL transaction workflow. No new defects were observed in these scenarios.
