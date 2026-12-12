# Bug Log

| ID | Severity | Steps | Expected | Original observation | Owner | Status and retest |
|---|---|---|---|---|---|---|
| B2 | Medium | Open `/` while logged out at 390 px. | Navigation offers a hamburger menu. | The links wrapped and there was no hamburger menu. | Shared base template owner | **Fixed — Pass.** In Brave at 390 px, the hamburger menu started closed, revealed all three public navigation links when opened, and hid them when closed. |
| B3 | Low | Open `/` while logged out. | The homepage shows project content without scaffold text. | The page showed “LendLink Foundation,” “The Flask application is running,” and “Initial project setup completed.” | Shared base template/app factory owner | **Fixed — Pass.** In Brave at 390 px, the homepage showed the LendLink heading and new borrower and lender copy. The setup text was absent. |

The fixes are in the [shared template](../../app/templates/base.html). See the [manual testing checklist](../manual-testing.md) for the retest steps and scope.
