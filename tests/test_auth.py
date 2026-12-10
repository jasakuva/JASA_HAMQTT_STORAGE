from types import SimpleNamespace

import pytest

from hamqtt_store import auth
from hamqtt_store.auth import password_matches, set_password, valid_credentials


def test_credentials_require_username_and_six_character_password():
    assert valid_credentials("admin", "secret")
    assert not valid_credentials("", "secret")
    assert not valid_credentials("admin", "short")


def test_password_is_hashed_and_can_be_verified():
    user = SimpleNamespace(password_hash="", session_version=1)
    set_password(user, "secret")
    assert user.password_hash != "secret"
    assert password_matches(user, "secret")
    assert not password_matches(user, "wrong")
    assert user.session_version == 2


def test_password_initialization_handles_unset_session_version():
    user = SimpleNamespace(password_hash="", session_version=None)
    set_password(user, "secret")
    assert user.session_version == 1


class AdminSession:
    def __init__(self, user=None):
        self.user = user
        self.added = None
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def scalar(self, statement):
        return self.user

    def add(self, user):
        self.added = user
        self.user = user

    def commit(self):
        self.committed = True


def test_admin_environment_creates_user(monkeypatch):
    session = AdminSession()
    monkeypatch.setattr(auth, "SessionLocal", lambda: session)
    monkeypatch.setattr(
        auth,
        "settings",
        SimpleNamespace(admin_username="admin", admin_password="new-secret"),
    )

    assert auth.configure_admin_from_environment() is True
    assert session.added.username == "admin"
    assert session.added.enabled is True
    assert password_matches(session.added, "new-secret")
    assert session.committed is True


def test_admin_environment_replaces_existing_user(monkeypatch):
    user = SimpleNamespace(username="old", password_hash="", session_version=1, enabled=False)
    session = AdminSession(user)
    monkeypatch.setattr(auth, "SessionLocal", lambda: session)
    monkeypatch.setattr(
        auth,
        "settings",
        SimpleNamespace(admin_username="new-admin", admin_password="new-secret"),
    )

    assert auth.configure_admin_from_environment() is True
    assert user.username == "new-admin"
    assert user.enabled is True
    assert password_matches(user, "new-secret")
    assert user.session_version == 2


@pytest.mark.parametrize(
    ("admin_username", "admin_password", "message"),
    [
        ("admin", None, "must be set together"),
        ("", "secret", "must be set together"),
        ("admin", "short", "must contain at least 6 characters"),
    ],
)
def test_admin_environment_rejects_incomplete_or_invalid_credentials(
    monkeypatch, admin_username, admin_password, message
):
    monkeypatch.setattr(
        auth,
        "settings",
        SimpleNamespace(admin_username=admin_username or None, admin_password=admin_password),
    )

    with pytest.raises(RuntimeError, match=message):
        auth.configure_admin_from_environment()