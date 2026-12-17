"""A small, agent-friendly wrapper around the Google Drive API."""

from __future__ import annotations

import io
import mimetypes
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

from .auth import get_credentials

FOLDER_MIME = "application/vnd.google-apps.folder"

# Google-native files can't be downloaded as binary; export them to PDF.
DOC_EXPORT_MIME = {
    "application/vnd.google-apps.document": "application/pdf",
    "application/vnd.google-apps.spreadsheet": "application/pdf",
    "application/vnd.google-apps.presentation": "application/pdf",
    "application/vnd.google-apps.drawing": "application/pdf",
}

DEFAULT_FIELDS = "files(id,name,mimeType,size,modifiedTime,webViewLink)"


class GoogleDriveClient:
    """Connects to the user's Google Drive and exposes simple operations."""

    def __init__(
        self,
        credentials_path: str | Path | None = None,
        token_path: str | Path | None = None,
        scopes: list[str] | None = None,
        allow_browser: bool = True,
    ):
        creds = get_credentials(
            credentials_path, token_path, scopes, allow_browser=allow_browser
        )
        self._service = build("drive", "v3", credentials=creds)

    # ------------------------------------------------------------------ list
    def list_files(
        self,
        folder_id: str = "root",
        query: str | None = None,
        page_size: int = 100,
        fields: str = DEFAULT_FIELDS,
    ) -> list[dict]:
        """List non-trashed files in a folder (optionally filtered by query)."""
        q = f"'{folder_id}' in parents and trashed = false"
        if query:
            q += f" and {query}"
        result = (
            self._service.files()
            .list(q=q, pageSize=page_size, fields=fields)
            .execute()
        )
        return result.get("files", [])

    def search_files(self, name_contains: str, page_size: int = 100) -> list[dict]:
        """Search files whose name contains the given text."""
        safe = name_contains.replace("'", "\\'")
        return self.list_files(query=f"name contains '{safe}'", page_size=page_size)

    def get_file(self, file_id: str) -> dict:
        """Return full metadata for one file."""
        return self._service.files().get(file_id=file_id, fields="*").execute()

    # -------------------------------------------------------------- transfer
    def upload_file(
        self,
        local_path: str | Path,
        folder_id: str | None = None,
        name: str | None = None,
    ) -> dict:
        """Upload a local file (resumable). Returns the created file metadata."""
        path = Path(local_path)
        mime, _ = mimetypes.guess_type(path.name)
        body: dict = {"name": name or path.name}
        if folder_id:
            body["parents"] = [folder_id]
        media = MediaFileUpload(
            str(path),
            mimetype=mime or "application/octet-stream",
            resumable=True,
        )
        return (
            self._service.files()
            .create(body=body, media_body=media, fields="id,name,mimeType,webViewLink")
            .execute()
        )

    def download_file(
        self, file_id: str, local_path: str | Path | None = None
    ) -> Path:
        """Download a file. Google Docs/Sheets/Slides are exported to PDF.

        Returns the path the file was saved to.
        """
        meta = self.get_file(file_id)
        mime = meta.get("mimeType", "")

        if mime in DOC_EXPORT_MIME:
            request = self._service.files().export(
                file_id=file_id, mimeType=DOC_EXPORT_MIME[mime]
            )
            default_name = meta.get("name", "download") + ".pdf"
        else:
            request = self._service.files().get_media(file_id=file_id)
            default_name = meta.get("name", "download")

        out = Path(local_path) if local_path else Path(default_name)
        out.parent.mkdir(parents=True, exist_ok=True)

        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        out.write_bytes(buffer.getvalue())
        return out

    # ------------------------------------------------------------ organize
    def create_folder(self, name: str, parent_id: str = "root") -> dict:
        body = {"name": name, "mimeType": FOLDER_MIME, "parents": [parent_id]}
        return (
            self._service.files()
            .create(body=body, fields="id,name,webViewLink")
            .execute()
        )

    def delete_file(self, file_id: str, permanent: bool = False) -> None:
        """Trash a file (recoverable) or delete it permanently."""
        if permanent:
            self._service.files().delete(file_id=file_id).execute()
        else:
            self._service.files().update(
                file_id=file_id, body={"trashed": True}
            ).execute()

    def move_file(self, file_id: str, new_parent_id: str) -> dict:
        meta = self.get_file(file_id)
        old_parents = ",".join(meta.get("parents", []))
        return (
            self._service.files()
            .update(
                file_id=file_id,
                addParents=new_parent_id,
                removeParents=old_parents,
                fields="id,name,parents",
            )
            .execute()
        )

    def share_file(self, file_id: str, email: str, role: str = "reader") -> dict:
        """Share a file with a user. role: reader | commenter | writer."""
        body = {"type": "user", "role": role, "emailAddress": email}
        return (
            self._service.permissions()
            .create(fileId=file_id, body=body, fields="id,role,emailAddress")
            .execute()
        )

    def get_storage_quota(self) -> dict:
        return (
            self._service.about()
            .get(fields="storageQuota")
            .execute()
            .get("storageQuota", {})
        )
