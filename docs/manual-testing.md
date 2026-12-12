# Manual Testing Checklist

Fill in results after performing each check.

| ID | Role | Steps | Expected | Actual | Pass/Fail | Evidence |
|---|---|---|---|---|---|---|
| B2 | Logged-out visitor | Open the homepage at 390 px in Brave and click **Toggle navigation** twice. | The menu starts closed, opens on the first click, and closes on the second. | **Log in**, **Create account**, and **Register as a lender** were hidden initially, visible after the first click, and hidden after the second. | **Pass — Fixed** | Manual browser observation of all three menu states. |
| B3 | Logged-out visitor | Inspect the homepage at 390 px in Brave. | The homepage shows the LendLink heading and borrower and lender descriptions without setup text. | The new heading and descriptions appeared. The original setup messages were absent. | **Pass — Fixed** | Manual browser observation of the rendered copy. |

The retest used the logged-out Flask homepage rendered in a 390 CSS px frame in Brave. It covered the homepage copy and menu interaction. Link destinations were outside its scope.
