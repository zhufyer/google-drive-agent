"""OAuth 2.0 authentication for Google Drive.

Handles loading, refreshing, and creating credentials so that any agent can
connect to the user's Google Drive with a one-time browser consent.

File locations (overridable via env vars or function arguments):
  - credentials.json : the OAuth client file downloaded from Google Cloud
                       Console (see docs/GOOGLE_CLOUD_SETUP.md)
  - token.json       : the authorized token, created automatically on first
                       sign-in and refreshed silently afterwards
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


def _resolve_path(env_var: str, default: str) -> Path:
    return Path(os.environ.get(env_var, default)).expanduser()


def get_credentials(
    credentials_path: str | Path | None = None,
    token_path: str | Path | None = None,
    scopes: list[str] | None = None,
) -> Credentials:
    """Return valid OAuth credentials, running the consent flow if needed.

    1. If ``token.json`` exists and is still valid, reuse it.
    2. If it is expired but has a refresh token, refresh it silently.
    3. Otherwise, open a browser and ask the user to sign in (one time only).
    """
    creds_path = (
        Path(credentials_path)
        if credentials_path
        else _resolve_path(CREDENTIALS_ENV, DEFAULT_CREDENTIALS)
    )
    tok_path = (
        Path(token_path) if token_path else _resolve_path(TOKEN_ENV, DEFAULT_TOKEN)
    )
    scopes = scopes or SCOPES

    creds: Credentials | None = None
    if tok_path.exists():
        creds = Credentials.from_authorized_user_file(str(tok_path), scopes)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        tok_path.write_text(creds.to_json())
        return creds

    if not creds_path.exists():
        raise FileNotFoundError(
            f"OAuth client file not found: {creds_path}\n"
            "Follow docs/GOOGLE_CLOUD_SETUP.md to create a Google Cloud "
            "project, enable the Drive API, and download credentials.json."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), scopes)
    creds = flow.run_local_server(port=0)
    tok_path.write_text(creds.to_json())
    return creds
