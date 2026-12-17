"""google-drive-agent: connect any AI agent to your Google Drive via OAuth 2.0."""

from .auth import get_credentials
from .client import GoogleDriveClient

__all__ = ["GoogleDriveClient", "get_credentials"]
__version__ = "1.1.0"
