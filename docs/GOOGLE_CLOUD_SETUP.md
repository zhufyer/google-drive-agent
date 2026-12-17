# Google Cloud Console Setup (one time, ~5 minutes)

You only do this once. After it, `python -m google_drive_agent` works
forever — for you and for any agent you hand the kit to.

---

## Step 1 — Create a project

1. Open [console.cloud.google.com](https://console.cloud.google.com).
2. Top-left project selector → **New Project**.
3. Name it (e.g. `my-drive-agent`) → **Create**.

## Step 2 — Enable the Google Drive API

1. Left menu: **APIs & Services → Library**.
2. Search for `Google Drive API` → open it → **Enable**.

## Step 3 — Create the OAuth client

1. **APIs & Services → Credentials**.
2. **Create Credentials → OAuth client ID**.
3. Application type: **Desktop app** — ⚠️ important: a *Web application*
   client will fail later with `redirect_uri_mismatch`.
4. Give it a name → **Create**.
5. Click the download (⬇) button to save the JSON file.

## Step 4 — OAuth consent screen

1. **APIs & Services → OAuth consent screen**.
2. User type: **External** → **Create**.
3. **Scopes → Add or remove scopes**: tick
   `https://www.googleapis.com/auth/drive` → **Update**.
4. **Test users**: add your own Gmail address (while the app is in
   *Testing*, only listed users can sign in).

## Step 5 — Publish (avoids re-login every 7 days)

1. On the consent screen click **Publish app**.
2. The first sign-in shows an "unverified app" warning — this is expected
   for personal projects: click **Advanced → Go to project (unsafe)** and
   continue. (The warning only appears for your own project; publishing
   removes the 7-day token expiry.)

## Step 6 — Place the file

Save the downloaded JSON as `credentials.json` next to `AGENTS.md`:

```
google-drive-agent/
├── AGENTS.md
├── credentials.json   ← here
└── ...
```

## Step 7 — Connect

```bash
python -m google_drive_agent
```

A browser opens → sign in with **your** Google account → **Allow**.
The command prints `✅ CONNECTED` and you are done.

---

## Security notes

- Never commit or share `credentials.json` or `token.json` — they are in
  `.gitignore` for this reason.
- The token is equivalent to full access to your Drive; treat it like a
  password.
- To revoke access later:
  [myaccount.google.com/permissions](https://myaccount.google.com/permissions)
  → remove the app, or click **Reset credentials** in the Cloud Console.
