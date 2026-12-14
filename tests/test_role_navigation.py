"""Tests for role-based login redirection and authenticated navigation."""

import re

import pytest

from app import create_app
from app.extensions import db
from app.models import BorrowerProfile, Lender, User


class NavTestConfig:
    TESTING = True
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def nav_app():
    app = create_app(NavTestConfig)
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def nav_client(nav_app):
    return nav_app.test_client()


def make_borrower(app, email="borrower@example.com", with_profile=True):
    with app.app_context():
        user = User(email=email, role=User.ROLE_BORROWER)
        user.set_password("test-password")
        db.session.add(user)

        if with_profile:
            db.session.add(
                BorrowerProfile(
                    first_name="Test",
                    last_name="Borrower",
                    user=user,
                )
            )

        db.session.commit()
        return user.get_id()


def make_owner(app, email="owner@example.com"):
    with app.app_context():
        user = User(email=email, role=User.ROLE_OWNER)
        user.set_password("test-password")
        db.session.add(Lender(
            name="Approved lender", owner=user, status=Lender.STATUS_APPROVED
        ))
        db.session.commit()
        return user.get_id()


def force_login(client, user_id):
    with client.session_transaction() as session:
        session["_user_id"] = user_id


def csrf_token(client, path):
    page = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)


def login(client, email, password="test-password", next_url=None):
    role = "lender" if email == "owner@example.com" else "borrower"
    token = csrf_token(client, f"/login?role={role}")
    data = {"email": email, "password": password, "csrf_token": token}

    if next_url is None:
        return client.post("/login", query_string={"role": role}, data=data)

    return client.post("/login", query_string={"role": role, "next": next_url}, data=data)


# ---------------------------------------------------------------- redirection


def test_borrower_login_redirects_to_borrower_dashboard(nav_app, nav_client):
    make_borrower(nav_app)

    response = login(nav_client, "borrower@example.com")

    assert response.status_code == 302
    assert response.headers["Location"] == "/borrower/"


def test_owner_login_redirects_to_owner_dashboard(nav_app, nav_client):
    make_owner(nav_app)

    response = login(nav_client, "owner@example.com")

    assert response.status_code == 302
    assert response.headers["Location"] == "/owner/"


def test_invalid_credentials_do_not_redirect(nav_app, nav_client):
    make_borrower(nav_app)

    response = login(nav_client, "borrower@example.com", password="wrong-password")

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data


# ------------------------------------------------- authenticated auth pages


@pytest.mark.parametrize(
    "role, expected_location",
    [("borrower", "/borrower/"), ("owner", "/owner/")],
)
@pytest.mark.parametrize("path", ["/login", "/register"])
def test_authenticated_user_is_redirected_from_auth_pages(
    nav_app, nav_client, role, expected_location, path
):
    factory = make_borrower if role == "borrower" else make_owner
    force_login(nav_client, factory(nav_app))

    response = nav_client.get(path)

    assert response.status_code == 302
    assert response.headers["Location"] == expected_location


# ------------------------------------------------------- unsafe next handling


@pytest.mark.parametrize(
    "next_url",
    [
        "https://evil.example.com",
        "//evil.example.com",
        "/\\evil.example.com",
        "/owner/applications/1",
    ],
)
def test_login_ignores_next_parameter(nav_app, nav_client, next_url):
    make_borrower(nav_app)

    response = login(nav_client, "borrower@example.com", next_url=next_url)

    assert response.status_code == 302
    assert response.headers["Location"] == "/borrower/"


# ----------------------------------------------------------------- navigation


def test_borrower_navigation_shows_borrower_links(nav_app, nav_client):
    force_login(nav_client, make_borrower(nav_app))

    response = nav_client.get("/")
    assert response.status_code == 302
    assert response.location == "/borrower/"
    body = nav_client.get(response.location).get_data(as_text=True)
    assert 'class="navbar-brand fw-bold" href="/borrower/"' in body

    assert 'href="/borrower/"' in body
    assert 'href="/borrower/lenders"' in body
    assert 'href="/borrower/offerings"' in body
    assert 'href="/borrower/applications"' in body
    assert 'href="/owner/"' not in body
    assert 'href="/reports/"' not in body
    assert 'href="/payments/"' not in body


def test_owner_navigation_shows_owner_links(nav_app, nav_client):
    force_login(nav_client, make_owner(nav_app))

    response = nav_client.get("/")
    assert response.status_code == 302
    assert response.location == "/owner/"
    body = nav_client.get(response.location).get_data(as_text=True)
    assert 'class="navbar-brand fw-bold" href="/owner/"' in body

    assert 'href="/owner/"' in body
    assert 'href="/reports/"' in body
    assert 'href="/payments/"' in body
    assert 'href="/borrower/"' not in body


@pytest.mark.parametrize("path, registration", [
    ("/login?role=lender", "/register/lender"),
    ("/login?role=borrower", "/register"),
])
def test_login_keeps_home_and_registration_without_nav_menu(nav_client, path, registration):
    body = nav_client.get(path).get_data(as_text=True)
    header, content = body.split("</nav>", 1)
    assert 'href="/"' in header
    assert "navbar-toggler" not in header
    assert "primary-navigation" not in header
    assert f'href="{registration}"' in content


def test_guest_home_shows_role_links_only_in_content(nav_client):
    body = nav_client.get("/").get_data(as_text=True)

    header, content = body.split("</nav>", 1)
    assert header.count("<a ") == 1
    assert "navbar-toggler" not in header
    assert 'href="/login?role=lender"' in content
    assert 'href="/login?role=borrower"' in content
    assert 'href="/register/lender"' in content
    assert 'href="/register"' in body
    assert 'href="/borrower/"' not in body
    assert 'href="/owner/"' not in body
    assert "Log out" not in body


# ------------------------------------------------- cross-role access control


def test_borrower_cannot_access_owner_dashboard(nav_app, nav_client):
    force_login(nav_client, make_borrower(nav_app))

    assert nav_client.get("/owner/").status_code == 403


def test_owner_cannot_access_borrower_dashboard(nav_app, nav_client):
    force_login(nav_client, make_owner(nav_app))

    assert nav_client.get("/borrower/").status_code == 403


# ------------------------------------------------------- logout preservation


def make_admin(app):
    with app.app_context():
        user = User(email="admin@example.com", role=User.ROLE_ADMIN)
        user.set_password("test-password")
        db.session.add(user)
        db.session.commit()
        return user.get_id()


@pytest.mark.parametrize("factory, dashboard, target", [
    (make_borrower, "/borrower/", "/login?role=borrower"),
    (make_owner, "/owner/", "/login?role=lender"),
    (make_admin, "/admin/", "/admin/login"),
])
def test_confirmed_logout_returns_to_role_login(nav_app, nav_client, factory, dashboard, target):
    force_login(nav_client, factory(nav_app))
    page = nav_client.get(dashboard).text
    assert 'data-bs-target="#logoutModal"' in page
    assert 'data-bs-dismiss="modal">Cancel' in page
    assert 'method="post" action="/logout"' in page
    response = nav_client.post("/logout", data={"csrf_token": csrf_token(nav_client, dashboard)})
    assert response.location == target
    with nav_client.session_transaction() as session:
        assert "_user_id" not in session
    assert "logoutModal" not in nav_client.get(target).text


def test_logout_still_requires_post(nav_app, nav_client):
    make_borrower(nav_app)

    assert nav_client.get("/logout").status_code == 405


def test_logout_requires_csrf_token(nav_app, nav_client):
    force_login(nav_client, make_borrower(nav_app))

    assert nav_client.post("/logout").status_code == 400


# ------------------------------------------- redirect target actually renders


def test_borrower_redirect_target_renders(nav_app, nav_client):
    make_borrower(nav_app)
    response = login(nav_client, "borrower@example.com")

    assert nav_client.get(response.headers["Location"]).status_code == 200


def test_owner_redirect_target_renders(nav_app, nav_client):
    make_owner(nav_app)
    response = login(nav_client, "owner@example.com")

    assert nav_client.get(response.headers["Location"]).status_code == 200


@pytest.mark.parametrize("role, path, registration", [
    ("lender", "/owner/", "/register/lender"),
    ("borrower", "/borrower/", "/register"),
])
def test_login_role_label(nav_client, role, path, registration):
    login_path = f"/login?role={role}"
    assert login_path in nav_client.get(registration).text
    for page in (nav_client.get(login_path), nav_client.get(path, follow_redirects=True)):
        assert f">{role.title()} login</h1>" in page.text
        assert f'action="{login_path}"' in page.text
        assert f'aria-current="page">{role.title()}</a>' in page.text
        assert f'href="{registration}"' in page.text


@pytest.mark.parametrize("factory,email,role,other,dashboard", [
    (make_borrower, "borrower@example.com", "borrower", "lender", "/borrower/"),
    (make_owner, "owner@example.com", "lender", "borrower", "/owner/"),
])
def test_role_login_requires_matching_account(nav_app, nav_client, factory, email, role, other, dashboard):
    factory(nav_app)
    path = f"/login?role={other}"
    data = {"email": email, "password": "test-password", "csrf_token": csrf_token(nav_client, path)}
    mismatch = nav_client.post(path, data=data)
    assert mismatch.status_code == 200
    assert f"Select {role.title()} to log in." in mismatch.text
    with nav_client.session_transaction() as session:
        assert "_user_id" not in session
    assert nav_client.post(f"/login?role={role}", data=data).location == dashboard


@pytest.mark.parametrize("factory,email", [
    (make_borrower, "borrower@example.com"),
    (make_owner, "owner@example.com"),
])
def test_no_shared_or_admin_login_for_public_accounts(nav_app, nav_client, factory, email):
    factory(nav_app)
    assert nav_client.get("/login").location == "/"
    page = nav_client.get("/admin/login")
    assert b'Administrator login' in page.data
    assert b'action="/admin/login"' in page.data
    assert b'Account type' not in page.data
    assert b'/register' not in page.data
    data = {"email": email, "password": "test-password", "csrf_token": csrf_token(nav_client, "/admin/login")}
    for path in ("/login", "/login?role=admin", "/login?role=unknown", "/login?next=/owner/"):
        assert nav_client.post(path, data=data).status_code == 400
    for path in ("/admin/login", "/admin/login?role=borrower", "/admin/login?role=lender"):
        response = nav_client.post(path, data=data)
        assert b"Only administrator accounts" in response.data
        with nav_client.session_transaction() as session:
            assert "_user_id" not in session
