# Manual testing checklist

These results and screenshots document the earlier `3a86a1b` interface. For current retests, use the public role cards in place of the guest navigation menu and `/admin/login` for administrators.

All 16 scenarios passed on 13 December 2026. Codex used Playwright to operate Brave and reviewed browser output and screenshots. This records browser-assisted testing without a human tester signature. See the [baseline](qa/baseline.md) for the environment.

Use separate sessions for a seeded administrator, a new lender and a new borrower. Start with an empty catalog. The numbered screenshots follow execution order.

| ID | Role and action | Expected | Observed | Result | Screenshots |
|---|---|---|---|---|---|
| B2 | Guest at 390 px, toggle navigation twice | Closed, open, closed | All three links appeared together and disappeared again | Pass | [Start](qa/evidence/01-home.png) · [Open](qa/evidence/02-open.png) · [Closed](qa/evidence/03-closed.png) |
| B3 | Read the mobile homepage | Product copy replaces setup text | LendLink heading and both role descriptions visible, no scaffold text | Pass | [Home](qa/evidence/01-home.png) |
| A1 | Guest opens /admin/ | Require login | Login prompt preserved the admin destination | Pass | [Redirect](qa/evidence/04-guest.png) |
| A2 | Enter incorrect admin password | Refuse login | Invalid email or password shown | Pass | [Error](qa/evidence/05-invalid.png) |
| L1 | Register Harbor Lending | Queue for review | Submission confirmed, one pending registration | Pass | [Receipt](qa/evidence/06-registration.png) · [Queue](qa/evidence/07-admin.png) |
| D1 | Sign in as admin, review and approve Harbor Lending | Allow lender access | Approval confirmed and owner dashboard showed Approved | Pass | [Review result](qa/evidence/08-approved.png) · [Owner](qa/evidence/09-owner.png) |
| L2 | Owner creates Harbor Starter for ₱1,000–10,000 at 2% monthly for 2–6 months | Publish these terms | Offer listed with matching limits | Pass | [Offer](qa/evidence/10-offering.png) |
| U1 | Register Sam Rivera and log in | Open borrower dashboard | Account created and dashboard welcomed Sam | Pass | [Registration](qa/evidence/11-borrower.png) · [Dashboard](qa/evidence/12-dashboard.png) |
| A3 | Borrower opens /admin/ | Deny access | HTTP 403, no admin data | Pass | [Forbidden](qa/evidence/13-denied.png) |
| U2 | Browse offers at 390 px and request ₱500 for 3 months | Block below-minimum amount | Brave required at least 1000 and stayed on form | Pass | [Catalog](qa/evidence/14-catalog.png) · [Validation](qa/evidence/15-range.png) |
| U3 | Change amount to ₱6,000, preview, accept terms and submit | Create pending application | Preview rendered and submission confirmed pending review | Pass | [Preview](qa/evidence/16-preview.png) · [Receipt](qa/evidence/17-applied.png) |
| L3 | Review application 1 and approve original terms | Create repayment schedule | Pending changed to Approved with three installments | Pass | [Review](qa/evidence/18-review.png) · [Schedule](qa/evidence/19-approved.png) |
| L4 | Record ₱6,000 disbursement | Activate loan | Active status and confirmation shown | Pass | [Disbursement](qa/evidence/20-disbursed.png) |
| L5 | Record ₱1,000 payment and open reports | ₱6,360 due less ₱1,000 paid | One active loan, ₱1,000 collected and ₱5,360 outstanding | Pass | [Payment](qa/evidence/21-paid.png) · [Report](qa/evidence/22-report.png) |
| U4 | Borrower opens loan 1 at 390 px | Show active loan and schedule | Harbor Starter, ₱6,000, 3 months, active with repayment details | Pass | [Loan](qa/evidence/23-loan.png) |
| A4 | Log out and revisit /borrower/ | Require login again | Logout confirmed and dashboard redirected to login | Pass | [Logout](qa/evidence/24-logout.png) · [Redirect](qa/evidence/25-protected.png) |

At 390 × 844 CSS pixels the homepage, login, catalog, application, preview, confirmation and loan detail pages had zero document-level horizontal overflow. Screenshots capture the full scrollable page. The amount check exercised native browser validation.
