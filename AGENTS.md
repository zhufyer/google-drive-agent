# Google Drive — Agent Instructions

This kit connects **you (the agent)** to the **user's Google Drive** using
OAuth 2.0 — no API keys, no passwords, no manual file juggling. Hand this
file to any agent and it can operate the Drive immediately.

> **Golden rule:** never ask the user for their Google password. Authentication
> always happens through the official Google OAuth consent screen.

---

## 1. Connect — one command

Run this **once per session**, from this folder:

```bash
python -m google_drive_agent
```

That single command does everything, automatically:

1. installs any missing Python dependencies,
2. signs in (opens the browser only the very first time; the token is then
   reused and refreshed silently forever),
3. verifies real Drive access and prints a verdict.

**Act on its last line:**

| Last line | What you do |
|---|---|
| `✅ CONNECTED` | You are connected. Do the user's task now (sections 2–3). |
| `❌ CREDENTIALS_MISSING` | The one-time Cloud Console setup is not done. Show the user `docs/GOOGLE_CLOUD_SETUP.md` (~5 min, once ever) and wait for `credentials.json`. Do not improvise. |
| `❌ AUTH_FAILED` | Sign-in incomplete. Ask the user to run the same command in their own terminal and finish the browser step, then run it again. |
| `❌ DEPENDENCIES_FAILED` | Run `pip install -r requirements.txt`, then retry the command. |
| `❌ VERIFY_FAILED` | Show the user the error verbatim; do not retry blindly. |

Re-check an existing connection later without ever opening a browser:

```bash
python -m google_drive_agent --check
```

If `python` is not available on the machine, use `python3`.

---

## 2. Python API

Run all snippets **from this folder** (so `token.json` is found):

```python
from google_drive_agent import GoogleDriveClient

drive = GoogleDriveClient()          # already signed in after step 1

# Browse & search
for f in drive.list_files():                     # root folder
    print(f["name"], f["mimeType"])
hits = drive.search_files("quarterly report")
meta = drive.get_file(file_id)

# Transfer
drive.upload_file("local/notes.txt")                     # folder_id=None → root
path = drive.download_file(file_id, "downloads/out.pdf") # Docs/Sheets → PDF

# Organize
folder = drive.create_folder("Project X")
drive.move_file(file_id, new_parent_id=folder["id"])
drive.delete_file(file_id)                    # trash (recoverable)
drive.delete_file(file_id, permanent=True)    # permanent — only if user asked

# Share & inspect
drive.share_file(file_id, "friend@example.com", role="reader")  # reader|commenter|writer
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
gdrive setup                          # same as the one command above
gdrive auth                           # force a fresh sign-in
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

1. **Connect first, assume nothing.** Only after `✅ CONNECTED` touch any
   Drive data.
2. **Read before you write.** List/search first; never overwrite or delete
   blindly.
3. **Trash, don't destroy.** `delete_file` is recoverable by default — use
   `permanent=True` only when the user explicitly asks.
4. **Report back.** After every upload/download/move, show the file name and
   `webViewLink` so the user can verify.
5. **Never print secrets.** Do not paste `credentials.json` or `token.json`
   contents into chat, logs, or commits.
6. **Large files are fine.** Uploads are resumable; downloads stream in
   chunks — the client handles both.
7. **Google-native files** (Docs, Sheets, Slides) cannot be downloaded as
   binary; the client exports them to PDF. Tell the user if they need
   another format.

---

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| `❌ CREDENTIALS_MISSING` | User follows `docs/GOOGLE_CLOUD_SETUP.md` (once, ~5 min) and places `credentials.json` next to this file → you re-run the one command |
| Browser won't open / headless server | User runs the one command on their own computer once, then copies the generated `token.json` into this folder |
| `redirect_uri_mismatch` | The OAuth client must be type **Desktop app** (not Web) — recreate it (setup guide, step 3) |
| "Access blocked: app not verified" | Expected for personal projects → click **Advanced → Go to project (unsafe)**. To remove the warning permanently, publish the app (setup guide, step 5) |
| Token keeps expiring every 7 days | The app is in *Testing* mode → **Publish app** (setup guide, step 5) |
| `insufficientPermissions` | The consent screen is missing the Drive scope — add `https://www.googleapis.com/auth/drive` (setup guide, step 4) |
| `❌ DEPENDENCIES_FAILED` | `pip install -r requirements.txt` then retry |

---

## 6. Security

- `credentials.json` and `token.json` are secrets — they are in `.gitignore`;
  never commit or share them.
- The token grants access to the user's Drive. Treat it like a password.
- Scopes default to full Drive access. To restrict, pass
  `scopes=["https://www.googleapis.com/auth/drive.file"]` to
  `GoogleDriveClient` (only files the app itself creates).
- To revoke access: https://myaccount.google.com/permissions → remove the app.
