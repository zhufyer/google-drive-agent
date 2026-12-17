"""Command-line interface: `gdrive <command> ...`"""

from __future__ import annotations

import argparse
import json
import sys

from .client import GoogleDriveClient


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="gdrive", description="Google Drive CLI for agents"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("auth", help="Sign in / refresh the OAuth token")
    sub.add_parser(
        "setup",
        help="One-command setup: deps + sign-in + verify "
        "(same as `python -m google_drive_agent`)",
    )

    p = sub.add_parser("list", help="List files in a folder")
    p.add_argument("--folder", default="root")

    p = sub.add_parser("search", help="Search files by name")
    p.add_argument("query")

    p = sub.add_parser("upload", help="Upload a local file")
    p.add_argument("path")
    p.add_argument("--folder", default=None)
    p.add_argument("--name", default=None)

    p = sub.add_parser("download", help="Download a file by ID")
    p.add_argument("file_id")
    p.add_argument("out", nargs="?", default=None)

    p = sub.add_parser("info", help="Show file metadata")
    p.add_argument("file_id")

    p = sub.add_parser("mkdir", help="Create a folder")
    p.add_argument("name")
    p.add_argument("--parent", default="root")

    p = sub.add_parser("delete", help="Trash (or permanently delete) a file")
    p.add_argument("file_id")
    p.add_argument("--permanent", action="store_true")

    p = sub.add_parser("share", help="Share a file with a user")
    p.add_argument("file_id")
    p.add_argument("email")
    p.add_argument(
        "--role", default="reader", choices=["reader", "commenter", "writer"]
    )

    sub.add_parser("quota", help="Show storage quota")

    args = parser.parse_args(argv)

    if args.command == "auth":
        GoogleDriveClient()
        print("✅ Connected to Google Drive.")
        return 0

    if args.command == "setup":
        from .__main__ import main as setup_main

        return setup_main([])

    drive = GoogleDriveClient()

    if args.command == "list":
        _print(drive.list_files(folder_id=args.folder))
    elif args.command == "search":
        _print(drive.search_files(args.query))
    elif args.command == "upload":
        _print(drive.upload_file(args.path, folder_id=args.folder, name=args.name))
    elif args.command == "download":
        print(f"Saved to {drive.download_file(args.file_id, args.out)}")
    elif args.command == "info":
        _print(drive.get_file(args.file_id))
    elif args.command == "mkdir":
        _print(drive.create_folder(args.name, parent_id=args.parent))
    elif args.command == "delete":
        drive.delete_file(args.file_id, permanent=args.permanent)
        print("Deleted." if args.permanent else "Moved to trash.")
    elif args.command == "share":
        _print(drive.share_file(args.file_id, args.email, role=args.role))
    elif args.command == "quota":
        _print(drive.get_storage_quota())

    return 0


if __name__ == "__main__":
    sys.exit(main())
