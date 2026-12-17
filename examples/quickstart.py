"""Quickstart demo: list root, upload a file, download it back.

Run from the kit's root folder:
    python examples/quickstart.py
"""

from google_drive_agent import GoogleDriveClient

drive = GoogleDriveClient()

print("📁 Root folder:")
for f in drive.list_files():
    print(" -", f["name"])

# Upload this very file as a demo
uploaded = drive.upload_file(__file__, name="quickstart.py (uploaded by agent)")
print("Uploaded:", uploaded["webViewLink"])

# Download it back
saved = drive.download_file(uploaded["id"], "downloads/quickstart-copy.py")
print("Downloaded to:", saved)

print("Storage quota:", drive.get_storage_quota())
