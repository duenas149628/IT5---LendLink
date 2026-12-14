
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.auth import auth
from app.auth.forms import (
    LoginForm,
    RegistrationForm,
    LenderRegistrationForm,
)
from app.extensions import db
from app.models import BorrowerProfile, Lender, User


DUPLICATE_EMAIL_MESSAGE = "An account with this email already exists."


def find_user_by_email(email):
    return db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()


def role_dashboard_endpoint(user):
    """Return the landing page endpoint for the given user's role."""
    if user.has_role(User.ROLE_ADMIN):
        return "admin.dashboard"

    if user.has_role(User.ROLE_OWNER):
        return "lender.dashboard"

    if user.has_role(User.ROLE_BORROWER):
        return "borrower.dashboard"

    abort(403)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(role_dashboard_endpoint(current_user)))

    role = request.args.get("role")
    if role is None and request.method == "GET":
        destination = request.args.get("next", "")
        if destination.startswith(("/owner/", "/reports/", "/payments/")):
            role = "lender"
        elif destination.startswith("/borrower/"):
            role = "borrower"

    if role not in ("borrower", "lender"):
        if request.method == "POST":
            abort(400)
        return redirect(url_for("index"))
    return _login_for(role)


@auth.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for(role_dashboard_endpoint(current_user)))
    return _login_for("admin")


def _login_for(role):
    required_role = {
        "admin": User.ROLE_ADMIN,
        "lender": User.ROLE_OWNER,
        "borrower": User.ROLE_BORROWER,
    }[role]
    form = LoginForm()

    if form.validate_on_submit():
        user = find_user_by_email(form.email.data)

        if user is None or not user.check_password(form.password.data):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", form=form, role=role)

        if not user.is_active:
            flash("This account is inactive. Contact the administrator.", "danger")
            return render_template("auth/login.html", form=form, role=role)

        if not user.has_role(required_role):
            if role == "admin":
                message = "Only administrator accounts can log in here."
            elif user.has_role(User.ROLE_ADMIN):
                message = "Use the administrator login page."
            else:
                correct = "Borrower" if user.has_role(User.ROLE_BORROWER) else "Lender"
                message = f"This is a {correct.lower()} account. Select {correct} to log in."
            flash(message, "warning")
            return render_template("auth/login.html", form=form, role=role)

        endpoint = role_dashboard_endpoint(user)

        login_user(user)
        flash("You have logged in successfully.", "success")

        # Deliberately ignore any ?next= parameter: redirecting to a
        # user-supplied URL is an open-redirect risk, so the destination
        # is decided only by the authenticated user's role.
        return redirect(url_for(endpoint))

    return render_template("auth/login.html", form=form, role=role)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for(role_dashboard_endpoint(current_user)))

    form = RegistrationForm()

    if form.validate_on_submit():
        email = form.email.data

        if find_user_by_email(email) is not None:
            form.email.errors.append(DUPLICATE_EMAIL_MESSAGE)
            return render_template("auth/register.html", form=form)

        user = User(
            email=email,
            role=User.ROLE_BORROWER,
        )
        user.set_password(form.password.data)

        profile = BorrowerProfile(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            phone=form.phone.data or None,
            address=form.address.data,
            user=user,
        )

        try:
            db.session.add(user)
            db.session.add(profile)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            if find_user_by_email(email) is None:
                raise
            form.email.errors.append(DUPLICATE_EMAIL_MESSAGE)
            return render_template("auth/register.html", form=form)

        flash("Your account has been created. You can now log in.", "success")
        return redirect(url_for("auth.login", role="borrower"))

    return render_template("auth/register.html", form=form)


@auth.route("/register/lender", methods=["GET", "POST"])
def register_lender():
    if current_user.is_authenticated:
        return redirect(url_for(role_dashboard_endpoint(current_user)))

    form = LenderRegistrationForm()

    if form.validate_on_submit():
        email = form.email.data

        if find_user_by_email(email) is not None:
            form.email.errors.append(DUPLICATE_EMAIL_MESSAGE)
            return render_template(
                "auth/register_lender.html",
                form=form,
            )

        user = User(
            email=email,
            role=User.ROLE_OWNER,
            is_active=True,
        )
        user.set_password(form.password.data)

        lender = Lender(
            name=form.name.data,
            description=form.description.data or None,
            business_address=form.business_address.data,
            status=Lender.STATUS_PENDING,
            owner=user,
        )

        try:
            db.session.add(user)
            db.session.add(lender)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()

            if find_user_by_email(email) is not None:
                form.email.errors.append(DUPLICATE_EMAIL_MESSAGE)
            else:
                flash(
                    "Registration could not be completed. Please try again.",
                    "danger",
                )

            return render_template(
                "auth/register_lender.html",
                form=form,
            )

        except SQLAlchemyError:
            db.session.rollback()

            flash(
                "Registration could not be completed. Please try again.",
                "danger",
            )

            return render_template(
                "auth/register_lender.html",
                form=form,
            )

        flash(
            "Your lender registration has been submitted. "
            "You can log in to check your registration status.",
            "success",
        )

        return redirect(url_for("auth.login", role="lender"))

    return render_template(
        "auth/register_lender.html",
        form=form,
    )


@auth.route("/logout", methods=["POST"])
def logout():
    was_admin = current_user.is_authenticated and current_user.has_role(User.ROLE_ADMIN)
    role = None
    if current_user.is_authenticated:
        role = {User.ROLE_OWNER: "lender", User.ROLE_BORROWER: "borrower"}.get(current_user.role)
        logout_user()
        flash("You have logged out.", "success")

    if role is None:
        return redirect(url_for("auth.admin_login" if was_admin else "index"))
    return redirect(url_for("auth.login", role=role))
