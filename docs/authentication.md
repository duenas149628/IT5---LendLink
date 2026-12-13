# Authentication

## Accounts
- Public registration at `/register` always creates a borrower.
- Public lender registration at `/register/lender` creates a lender owner account and a pending lender record. A platform administrator can approve or reject the lender. Operational access requires approval.
- Platform administrator accounts are provisioned through the CLI.
- There are no staff accounts.

## Sign in

Administrators sign in at `/admin/login`. Borrowers use `/login?role=borrower` and lenders use `/login?role=lender`. Each form accepts only its own account type. Visiting `/login` directly opens the public role selection page.

## Create a lender owner
Run from the project root, with `.venv` active and `.env` configured:

```
flask --app run create-owner
```

Enter the owner's email, then the password twice (8 to 128 characters).
The password is hidden. Never put it in a file, chat or commit.

An existing account is never changed or promoted.
This command does not create a lender record.

## Create a platform administrator

Run from the project root with `.venv` active and `.env` configured:

```powershell
python -m flask --app run.py create-admin
```

Enter the administrator email and confirm a password of 8 to 128 characters at the hidden prompt. Use a new email address. The command leaves existing accounts and roles intact.

## Tests
Install `requirements.txt` and `pytest`, then run `python -m pytest`.
