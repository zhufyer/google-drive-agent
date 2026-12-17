"""OAuth 2.0 authentication for Google Drive.

Handles loading, refreshing, and creating credentials so that any agent can
connect to the user's Google Drive with a one-time browser consent.

File locations (overridable via env vars or function arguments):
  - credentials.json : the OAuth client file downloaded from Google Cloud
                       Console (see docs/GOOGLE_CLOUD_SETUP.md)
  - token.json       : the authorized token, created automatically on first
                       sign-in and refreshed silently afterwards

``credentials.json`` is searched in this order:
  explicit argument -> $GOOGLE_DRIVE_CREDENTIALS -> current directory ->
  kit root -> ~/.google_drive_agent/
"""

from __future__ import annotations

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Default scope: full access to the user's Google Drive.
# For a more restricted setup use "https://www.googleapis.com/auth/drive.file"
# (only files the app itself creates).
SCOPES = ["https://www.googleapis.com/auth/drive"]

CREDENTIALS_ENV = "GOOGLE_DRIVE_CREDENTIALS"
TOKEN_ENV = "GOOGLE_DRIVE_TOKEN"

DEFAULT_CREDENTIALS = "credentials.json"
DEFAULT_TOKEN = "token.json"


def _resolve_token_path(token_path: str | Path | None = None) -> Path:
    if token_path:
        return Path(token_path).expanduser()
    env = os.environ.get(TOKEN_ENV)
    return Path(env).expanduser() if env else Path(DEFAULT_TOKEN)


def find_credentials(credentials_path: str | Path | None = None) -> Path | None:
    """Locate credentials.json; None if it cannot be found anywhere."""
    if credentials_path:
        path = Path(credentials_path).expanduser()
        return path if path.exists() else None

    env = os.environ.get(CREDENTIALS_ENV)
    if env and Path(env).expanduser().exists():
        return Path(env).expanduser()

    for candidate in (
        Path.cwd() / DEFAULT_CREDENTIALS,
        Path(__file__).resolve().parent.parent / DEFAULT_CREDENTIALS,
        Path.home() / ".google_drive_agent" / DEFAULT_CREDENTIALS,
    ):
        if candidate.exists():
            return candidate
    return None


def get_credentials(
    credentials_path: str | Path | None = None,
    token_path: str | Path | None = None,
    scopes: list[str] | None = None,
    allow_browser: bool = True,
) -> Credentials:
    """Return valid OAuth credentials.

    1. If ``token.json`` exists and is still valid, reuse it.
    2. If it is expired but has a refresh token, refresh it silently.
    3. Otherwise open a browser for one-time consent — unless
       ``allow_browser=False``, in which case a RuntimeError is raised
       (used by ``--check`` so verification never blocks on a browser).
    """
    tok_path = _resolve_token_path(token_path)
    scopes = scopes or SCOPES

    creds: Credentials | None = None
    if tok_path.exists():
        creds = Credentials.from_authorized_user_file(str(tok_path), scopes)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            tok_path.write_text(creds.to_json())
            return creds
        except Exception:  # noqa: BLE001 — fall through to a fresh sign-in
            creds = None

    # A fresh browser sign-in needs the OAuth client file.
    creds_path = find_credentials(credentials_path)
    if creds_path is None:
        raise FileNotFoundError(
            "OAuth client file 'credentials.json' not found (and no valid "
            "token.json). See docs/GOOGLE_CLOUD_SETUP.md to create it, or set "
            f"{CREDENTIALS_ENV}."
        )
    if not allow_browser:
        raise RuntimeError(
            "Not signed in (or the token expired). "
            "Run `python -m google_drive_agent` once to sign in."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), scopes)
    creds = flow.run_local_server(port=0)
    tok_path.write_text(creds.to_json())
    return creds
