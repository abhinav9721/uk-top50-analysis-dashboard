"""Login gate for the dashboard.

Credentials
-----------
Production: define users in Streamlit secrets (``.streamlit/secrets.toml`` locally, or the
"Secrets" box of the app on Streamlit Community Cloud). See ``.streamlit/secrets.toml.example``.
Passwords are never stored in plain text: generate a hash with
``python scripts/make_password_hash.py``.

Demo mode: if no secrets are configured the app falls back to a built-in DEMO account so it
still runs out of the box. Demo credentials are public (they are in this repository), so
configure secrets before sharing the deployed link.

The pure functions (hash / verify / authenticate / load_users) do not import Streamlit so they
can be unit-tested; the UI functions import it lazily.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets as _secrets
import time

ITERATIONS = 200_000
MAX_ATTEMPTS = 5
LOCK_SECONDS = 60

DEMO_USERNAME = "demo"
DEMO_PASSWORD = "atlantic123"


# --------------------------------------------------------------------------- #
# pure helpers (testable without Streamlit)
# --------------------------------------------------------------------------- #
def hash_password(password: str, salt: bytes | None = None, iterations: int = ITERATIONS) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters, salt_hex, digest_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters))
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


# a fixed dummy hash so unknown usernames cost the same time as wrong passwords
_DUMMY_HASH = hash_password(_secrets.token_hex(8), salt=b"\x00" * 16, iterations=ITERATIONS)


def demo_users() -> dict:
    return {
        DEMO_USERNAME: {
            "name": "Demo user",
            "role": "admin",
            "password_hash": hash_password(DEMO_PASSWORD, salt=b"atlantic-demo-salt"),
        }
    }


def load_users(secrets_obj=None) -> tuple[dict, bool]:
    """Return (users, is_demo). ``secrets_obj`` is st.secrets or any mapping."""
    try:
        users = secrets_obj["auth"]["users"] if secrets_obj is not None else None
    except Exception:  # missing secrets file / key
        users = None
    if not users:
        return demo_users(), True
    clean: dict = {}
    for uname in users:
        entry = users[uname]
        clean[str(uname).lower()] = {
            "name": str(entry.get("name", uname)),
            "role": str(entry.get("role", "viewer")),
            "password_hash": str(entry["password_hash"]),
        }
    return clean, False


def authenticate(users: dict, username: str, password: str) -> dict | None:
    """Return the user record on success, otherwise None (constant-ish time)."""
    record = users.get((username or "").strip().lower())
    ok = verify_password(password or "", record["password_hash"] if record else _DUMMY_HASH)
    if record and ok:
        return {"username": username.strip().lower(), "name": record["name"], "role": record["role"]}
    return None


# --------------------------------------------------------------------------- #
# Streamlit UI
# --------------------------------------------------------------------------- #
LOGIN_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="collapsedControl"], header[data-testid="stHeader"] { display:none !important; }
.stApp { background: radial-gradient(1200px 600px at 15% 10%, #2C4170 0%, #1B2A49 45%, #101a30 100%); }
.block-container { padding-top: 3.5rem; max-width: 1100px; }
.scene { perspective: 900px; height: 230px; display:flex; justify-content:center; align-items:center; gap:34px; margin-bottom: 4px; }
.disc { width: 130px; height: 130px; border-radius: 50%;
        background:
          radial-gradient(circle, #E4572E 0 13%, #0c0c0c 14% 17%, transparent 18%),
          repeating-radial-gradient(circle, #151515 0 2px, #262626 3px 4px);
        box-shadow: 0 22px 30px rgba(0,0,0,.55), inset 0 0 0 2px #333;
        transform: rotateX(62deg) rotateZ(0deg); animation: spin 7s linear infinite, bob 4s ease-in-out infinite; }
.disc.big { width: 190px; height: 190px; animation-duration: 5s, 5s;
        background:
          radial-gradient(circle, #F2A541 0 13%, #0c0c0c 14% 17%, transparent 18%),
          repeating-radial-gradient(circle, #151515 0 2px, #2b2b2b 3px 4px); }
.disc.teal { animation-duration: 9s, 3.5s;
        background:
          radial-gradient(circle, #17A398 0 13%, #0c0c0c 14% 17%, transparent 18%),
          repeating-radial-gradient(circle, #151515 0 2px, #262626 3px 4px); }
@keyframes spin { from { transform: rotateX(62deg) rotateZ(0deg);} to { transform: rotateX(62deg) rotateZ(360deg);} }
@keyframes bob  { 0%,100% { margin-top: 0; } 50% { margin-top: -14px; } }
.login-title { text-align:center; color:#fff; margin: 0 0 18px 0; }
.login-title h1 { color:#fff; font-size:1.9rem; margin:0; letter-spacing:.01em; }
.login-title p { color:#C9D3EA; margin:6px 0 0 0; font-size:.95rem; }
div[data-testid="stForm"] { background:#fff; border:none; border-radius:20px; padding: 26px 28px 20px 28px;
        box-shadow: 0 30px 60px rgba(0,0,0,.45), 0 8px 18px rgba(0,0,0,.25);
        transform: perspective(1000px) rotateX(3deg); transition: transform .35s ease, box-shadow .35s ease; }
div[data-testid="stForm"]:hover { transform: perspective(1000px) rotateX(0deg) translateY(-4px); box-shadow: 0 40px 70px rgba(0,0,0,.5); }
.demo-note { background:#FFF6F1; border:1px solid #FAD9CB; color:#1B2A49; border-radius:12px; padding:10px 14px; font-size:.85rem; margin-top:12px; }
.foot { text-align:center; color:#9fb0d3; font-size:.78rem; margin-top:18px; }
</style>
"""


def _login_page(users: dict, is_demo: bool) -> None:
    import streamlit as st

    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="scene"><div class="disc teal"></div><div class="disc big"></div><div class="disc"></div></div>'
        '<div class="login-title"><h1>UK Top 50 Market Intelligence</h1>'
        "<p>Atlantic Recording Corporation - management dashboard. Please sign in.</p></div>",
        unsafe_allow_html=True,
    )
    left, mid, right = st.columns([1, 1.25, 1])
    with mid:
        locked_for = int(st.session_state.get("lock_until", 0) - time.time())
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="your username")
            password = st.text_input("Password", type="password", placeholder="your password")
            submitted = st.form_submit_button("Sign in", use_container_width=True, disabled=locked_for > 0)
        if locked_for > 0:
            st.error(f"Too many failed attempts. Try again in {locked_for} seconds.")
        elif submitted:
            user = authenticate(users, username, password)
            if user:
                st.session_state["auth_user"] = user
                st.session_state["fail_count"] = 0
                st.rerun()
            else:
                st.session_state["fail_count"] = st.session_state.get("fail_count", 0) + 1
                if st.session_state["fail_count"] >= MAX_ATTEMPTS:
                    st.session_state["lock_until"] = time.time() + LOCK_SECONDS
                    st.session_state["fail_count"] = 0
                    st.error(f"Too many failed attempts. Locked for {LOCK_SECONDS} seconds.")
                else:
                    left_tries = MAX_ATTEMPTS - st.session_state["fail_count"]
                    st.error(f"Incorrect username or password. {left_tries} attempt(s) left.")
        if is_demo:
            st.markdown(
                f'<div class="demo-note"><b>Demo mode.</b> No user accounts are configured, so the built-in demo login is active: '
                f"<code>{DEMO_USERNAME}</code> / <code>{DEMO_PASSWORD}</code>. These credentials are public - "
                "set real users in the Streamlit secrets before sharing this app.</div>",
                unsafe_allow_html=True,
            )
        st.markdown('<div class="foot">Access is logged to the session only. Contact the data team for an account.</div>',
                    unsafe_allow_html=True)


def require_login() -> dict | None:
    """Call at the top of app.py. Returns the signed-in user, or None after rendering the login page."""
    import streamlit as st

    user = st.session_state.get("auth_user")
    if user:
        return user
    try:
        secrets_obj = st.secrets
        users, is_demo = load_users(secrets_obj)
    except Exception:
        users, is_demo = demo_users(), True
    _login_page(users, is_demo)
    return None


def sidebar_account(user: dict) -> None:
    """Show who is signed in and a sign-out button in the sidebar."""
    import streamlit as st

    st.sidebar.markdown(f"**👤 {user['name']}**  \n`{user['role']}`")
    if st.sidebar.button("Sign out", use_container_width=True):
        for key in ["auth_user", "fail_count", "lock_until"]:
            st.session_state.pop(key, None)
        st.rerun()
    st.sidebar.markdown("---")
