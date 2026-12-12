# Manual Testing Checklist



Database-backed borrower and lender cases are blocked because local MySQL has no `lendlink` database (ERROR 1049). Guest UI results below are based on the user's local browser observations; screenshot files were not saved.



| ID | Role | Steps | Expected | Actual | Pass/Fail | Evidence |

|---|---|---|---|---|---|---|

| E1 | Guest | Open `/` while logged out. | LendLink landing page appears without setup placeholder text. | User reports new landing page displays without the placeholder. | Pass | Browser observation; screenshot not saved |

| E2 | Guest | Set viewport to 390 px; open and close the navbar hamburger. | Hamburger reveals and hides guest navigation links. | User reports the hamburger works at 390 px. | Pass | Browser observation; screenshot not saved |

| E3 | Guest | Open `/` at 1440 px. | Navigation links display normally. | User reports navigation displays normally at 1440 px. | Pass | Browser observation; screenshot not saved |

| E4 | Guest | Open login and registration pages. | Pages load and guest navigation remains usable. | Not checked. | Not checked |   |

| E5 | Borrower | Log in, then log out. | Login establishes borrower session; logout ends it. | Not checked. | Not checked |   |

| E6 | Borrower | Submit a loan application using test data. | Application is saved and visible to the borrower. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |

| E7 | Lender/Owner | Log in and review a test application. | Authorized lender can approve or reject the application. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |

| E8 | Lender/Owner | Disburse an approved test loan. | Disbursement is recorded and reflected in the loan. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |

| E9 | Borrower | Record a test payment. | Payment and allocation appear in loan history. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |

| E10 | Lender/Owner | Reverse a test payment. | Reversal is recorded; original payment remains auditable. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |

| E11 | Lender/Owner | Open reports after test loan activity. | Report reflects loan, disbursement, payment, and reversal data. | Blocked: local `lendlink` database is absent. | Blocked | `db current`: ERROR 1049, Unknown database `lendlink` |