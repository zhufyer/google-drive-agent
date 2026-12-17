# Google Drive Agent Kit

A self-contained Python kit that connects **any AI agent** to your Google
Drive via OAuth 2.0. One command, no API keys, no passwords.

## One command

```bash
python -m google_drive_agent
```

It installs missing dependencies, signs in (browser only the first time),
verifies access, and prints `✅ CONNECTED`. That is all an agent needs.

## Contents

| Path | Purpose |
|---|---|
| `AGENTS.md` | Instructions for AI agents — hand this file to any agent |
| `google_drive_agent/` | Package: OAuth auth + Drive client + `gdrive` CLI |
| `docs/GOOGLE_CLOUD_SETUP.md` | One-time Google Cloud Console setup (English, ~5 min) |
| `examples/quickstart.py` | Minimal working example |
| `credentials.example.json` | Shape of the OAuth client file (sample only) |

## First-time setup (once, ~5 minutes)

1. Follow [`docs/GOOGLE_CLOUD_SETUP.md`](docs/GOOGLE_CLOUD_SETUP.md) to
   create `credentials.json`.
2. Run the one command above and click **Allow** in the browser.

After that every run is silent and instant (the token refreshes itself).

## Manual install

```bash
pip install -r requirements.txt
# or install the package itself:
pip install -e .
```

## Python API

```python
from google_drive_agent import GoogleDriveClient

drive = GoogleDriveClient()
print(drive.list_files())                        # root folder
drive.upload_file("notes.txt")                   # upload
drive.download_file("FILE_ID", "out.pdf")        # download (Docs → PDF)
drive.share_file("FILE_ID", "friend@example.com", role="reader")
```

## CLI

```bash
gdrive setup
gdrive list
gdrive search "report"
gdrive upload ./file.pdf
gdrive download FILE_ID
gdrive quota
```

## Environment overrides

```bash
export GOOGLE_DRIVE_CREDENTIALS=/path/to/credentials.json
export GOOGLE_DRIVE_TOKEN=/path/to/token.json
```

## Security

- `credentials.json` and `token.json` are secrets — listed in `.gitignore`;
  never commit or share them.
- The token grants access to the user's Drive; treat it like a password.
- Default scope is full Drive; use
  `scopes=["https://www.googleapis.com/auth/drive.file"]` for a narrower
  grant (only files the app itself creates).
