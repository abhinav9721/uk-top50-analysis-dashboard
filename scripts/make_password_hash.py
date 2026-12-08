"""Create a password hash for .streamlit/secrets.toml

    python scripts/make_password_hash.py
    python scripts/make_password_hash.py --user priya --name "Priya Sharma" --role admin
"""
import argparse
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.auth import hash_password  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="manager")
    ap.add_argument("--name", default="Atlantic Manager")
    ap.add_argument("--role", default="viewer", choices=["viewer", "admin"])
    a = ap.parse_args()
    pw = getpass.getpass("Password: ")
    if len(pw) < 8 or pw != getpass.getpass("Repeat password: "):
        sys.exit("Passwords differ or are shorter than 8 characters.")
    print("\nPaste this block into .streamlit/secrets.toml (or the app's Secrets on Streamlit Cloud):\n")
    print(f"[auth.users.{a.user}]")
    print(f'name = "{a.name}"')
    print(f'role = "{a.role}"')
    print(f'password_hash = "{hash_password(pw)}"')


if __name__ == "__main__":
    main()
