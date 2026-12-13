# Bug Log

| ID | Severity | Steps | Expected | Original observation | Owner | Status and retest |
|---|---|---|---|---|---|---|
| B2 | Medium | Open `/` while logged out at 390 px. | Navigation offers a hamburger menu. | The links wrapped and there was no hamburger menu. | Shared base template owner | **Fixed — Pass.** In Brave at 390 px, the hamburger menu started closed, revealed all three public navigation links when opened, and hid them when closed. |
| B3 | Low | Open `/` while logged out. | The homepage shows project content without scaffold text. | The page showed “LendLink Foundation,” “The Flask application is running,” and “Initial project setup completed.” | Shared base template/app factory owner | **Fixed — Pass.** In Brave at 390 px, the homepage showed the LendLink heading and new borrower and lender copy. The setup text was absent. |

The fixes are in the [shared template](../../app/templates/base.html). See the [manual testing checklist](../manual-testing.md) for the retest steps and scope.

## Integrated retest on 13 December 2026

Both fixes remain closed on `3a86a1b`. In headless Brave at 390 px, B2 passed the [initial](evidence/01-home.png), [expanded](evidence/02-open.png) and [collapsed](evidence/03-closed.png) checks. For B3, the [rendered homepage](evidence/01-home.png) showed borrower and lender descriptions without the original setup messages. No new defects were observed in the recorded scenarios.
