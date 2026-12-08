"""Authentication helpers (no Streamlit needed)."""
from src import auth


def test_hash_roundtrip_and_salt():
    h1, h2 = auth.hash_password("S3cret-pass"), auth.hash_password("S3cret-pass")
    assert h1 != h2  # random salt
    assert auth.verify_password("S3cret-pass", h1)
    assert not auth.verify_password("wrong", h1)
    assert h1.startswith("pbkdf2_sha256$")


def test_verify_rejects_malformed():
    assert not auth.verify_password("x", "plaintext")
    assert not auth.verify_password("x", "md5$1$00$00")
    assert not auth.verify_password("x", "")


def test_load_users_demo_when_no_secrets():
    users, demo = auth.load_users(None)
    assert demo and auth.DEMO_USERNAME in users
    users, demo = auth.load_users({})
    assert demo


def test_load_users_from_secrets():
    h = auth.hash_password("Pa55word!!")
    secrets = {"auth": {"users": {"Priya": {"name": "Priya S", "role": "admin", "password_hash": h}, "raj": {"password_hash": h}}}}
    users, demo = auth.load_users(secrets)
    assert not demo
    assert users["priya"]["role"] == "admin"
    assert users["raj"]["role"] == "viewer"  # default role


def test_authenticate():
    h = auth.hash_password("Pa55word!!")
    users = {"priya": {"name": "Priya", "role": "admin", "password_hash": h}}
    ok = auth.authenticate(users, "  PRIYA ", "Pa55word!!")
    assert ok and ok["role"] == "admin" and ok["username"] == "priya"
    assert auth.authenticate(users, "priya", "nope") is None
    assert auth.authenticate(users, "ghost", "Pa55word!!") is None
    assert auth.authenticate(users, "", "") is None
    assert auth.authenticate(users, None, None) is None


def test_demo_login_works():
    users, _ = auth.load_users(None)
    assert auth.authenticate(users, auth.DEMO_USERNAME, auth.DEMO_PASSWORD)
    assert auth.authenticate(users, auth.DEMO_USERNAME, "bad") is None
