# Google Drive — Agent Instructions

This kit connects **you (the agent)** to the **user's Google Drive** using
OAuth 2.0. After a one-time browser sign-in, you can list, search, upload,
download, organize, and share files — no API keys, no passwords.

> **Golden rule:** never ask the user for their Google password. Authentication
> is always done through the official Google OAuth consent screen.

---

## 1. Quick start (first run)

Run these from the kit's root folder:

```bash
pip install -r requirements.txt
python -c "from google_drive_agent import GoogleDriveClient; GoogleDriveClient(); print('connected')"
```

The second command opens a browser. The user signs in with **their own Google
account** and clicks **Allow**. A `token.json` file is created — from now on,
authentication is automatic (the token refreshes itself).

### If `credentials.json` is missing

Stop and tell the user: *"I need the OAuth client file. Please follow
`docs/GOOGLE_CLOUD_SETUP.md` (takes ~5 minutes) and place the downloaded file
as `credentials.json` next to this AGENTS.md."* Then continue from the quick
start above.

---

## 2. Python API

```python
from google_drive_agent import GoogleDriveClient

drive = GoogleDriveClient()          # uses ./credentials.json + ./token.json

# List the root folder
for f in drive.list_files():
    print(f["name"], f["mimeType"])

# Search by name
results = drive.search_files("report")

# Upload (folder_id=None means Drive root)
drive.upload_file("local/notes.txt")

# Download (Google Docs/Sheets/Slides are exported to PDF automatically)
drive.download_file(file_id, "downloads/out.pdf")

# Organize
folder = drive.create_folder("Project X")
drive.move_file(file_id, new_parent_id=folder["id"])
drive.delete_file(file_id)                    # trash (recoverable)
drive.delete_file(file_id, permanent=True)    # permanent delete

# Share
drive.share_file(file_id, "friend@example.com", role="reader")

# Storage
print(drive.get_storage_quota())
```

Custom file locations (env vars or arguments):

```bash
export GOOGLE_DRIVE_CREDENTIALS=/path/to/credentials.json
export GOOGLE_DRIVE_TOKEN=/path/to/token.json
```

```python
drive = GoogleDriveClient(credentials_path="...", token_path="...")
```

---

## 3. Command line

```bash
gdrive auth                      # force a fresh sign-in
gdrive list [--folder ID]
gdrive search "invoice"
gdrive upload ./file.pdf [--folder ID] [--name NAME]
gdrive download FILE_ID [out.pdf]
gdrive info FILE_ID
gdrive mkdir "New Folder" [--parent ID]
gdrive delete FILE_ID [--permanent]
gdrive share FILE_ID user@example.com [--role writer]
gdrive quota
```

---

## 4. Working rules for agents

1. **Read before you write.** List/search first; never overwrite or delete
   blindly. Deleting is trash by default — use `permanent=True` only when the
   user explicitly asks.
2. **Show the user what you did.** After uploads/downloads, print file names
   and `webViewLink`s so the user can verify in their browser.
3. **Never print secrets.** Do not paste `credentials.json` or `token.json`
   contents into chat, logs, or commits.
4. **Large files:** uploads are resumable; downloads stream in chunks — the
   client already handles both.
5. **Google-native files** (Docs, Sheets, Slides) cannot be downloaded as
   binary; the client exports them to PDF. Tell the user if they need another
   format.

---

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| `FileNotFoundError: credentials.json` | Follow `docs/GOOGLE_CLOUD_SETUP.md` |
| Browser doesn't open / headless server | Run the auth command on your own computer once, then copy the generated `token.json` to the server |
| `redirect_uri_mismatch` | The OAuth client must be type **Desktop app** (not Web) — recreate it |
| "Access blocked: app not verified" | Expected for personal projects → click **Advanced → Go to project (unsafe)**. To remove the warning, publish the app (see setup guide) |
| Token keeps expiring every 7 days | The app is in *Testing* mode → publish it (setup guide, step 5) |
| `insufficientPermissions` | The consent screen is missing the Drive scope — add `https://www.googleapis.com/auth/drive` (setup guide, step 4) |

---

## 6. Security

- `credentials.json` and `token.json` are secrets — they are in `.gitignore`;
  never commit or share them.
- The token grants access to the user's Drive. Treat it like a password.
- Scopes default to full Drive access. To restrict, pass
  `scopes=["https://www.googleapis.com/auth/drive.file"]` to
  `GoogleDriveClient` (only files the app itself creates).
