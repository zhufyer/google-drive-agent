"""One-command bootstrap for agents: ``python -m google_drive_agent``.

Does everything automatically:
  1. Installs missing Python dependencies (then re-runs itself).
  2. Signs in via OAuth (browser only on the very first run).
  3. Verifies Google Drive is reachable and prints a clear verdict.

Exit codes (for agents):
  0 = CONNECTED, 1 = dependencies failed, 2 = credentials missing,
  3 = auth failed, 4 = verification failed.
"""

from __future__ import annotations

import argparse
import importlib
import os
import subprocess
import sys

EXIT_OK = 0
EXIT_DEPS = 1
EXIT_NO_CREDS = 2
EXIT_AUTH = 3
EXIT_VERIFY = 4

_REQUIRED_MODULES = ("googleapiclient", "google.auth", "google_auth_oauthlib")
_PIP_PACKAGES = [
    "google-api-python-client>=2.0",
    "google-auth>=2.0",
    "google-auth-oauthlib>=1.0",
    "google-auth-httplib2>=0.1",
]


def _ensure_dependencies() -> None:
    """Install missing packages and re-exec so they become importable."""
    missing = []
    for module in _REQUIRED_MODULES:
        try:
            importlib.import_module(module)
        except ImportError:
            missing.append(module)
    if not missing:
        return
    print(f"[setup] Installing missing dependencies ({', '.join(missing)}) ...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", *_PIP_PACKAGES]
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        print("❌ DEPENDENCIES_FAILED")
        print(f"   pip install failed: {exc}")
        print("   Run manually:  pip install -r requirements.txt")
        sys.exit(EXIT_DEPS)
    os.execv(sys.executable, [sys.executable, *sys.argv])


def _gb(num_bytes: str | None) -> str | None:
    try:
        return f"{int(num_bytes) / 2**30:.1f}"
    except (TypeError, ValueError):
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m google_drive_agent",
        description=(
            "One-command Google Drive setup for AI agents: "
            "install dependencies, sign in, verify access."
        ),
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify an existing connection only; never opens a browser",
    )
    args = parser.parse_args(argv)

    title = "Google Drive Agent — check" if args.check else "Google Drive Agent — setup"
    print("=" * 58)
    print(f" {title}")
    print("=" * 58)

    _ensure_dependencies()
    print("[1/3] Dependencies ............ OK")

    from .client import GoogleDriveClient

    try:
        drive = GoogleDriveClient(allow_browser=not args.check)
    except FileNotFoundError as exc:
        print("[2/3] Sign-in ................. MISSING")
        print()
        print("❌ CREDENTIALS_MISSING")
        print(f"   {exc}")
        print()
        print("   Ask the user to follow docs/GOOGLE_CLOUD_SETUP.md")
        print("   (one time, ~5 minutes), then re-run:")
        print("       python -m google_drive_agent")
        return EXIT_NO_CREDS
    except Exception as exc:  # noqa: BLE001 — report any auth failure cleanly
        print("[2/3] Sign-in ................. FAILED")
        print()
        print("❌ AUTH_FAILED")
        print(f"   {exc}")
        print()
        print("   Ask the user to run `python -m google_drive_agent` in their own")
        print("   terminal and finish the browser sign-in, then run it again.")
        return EXIT_AUTH
    print("[2/3] Sign-in ................. OK")

    try:
        drive.list_files(page_size=3)  # proves real Drive access
        quota = drive.get_storage_quota()
    except Exception as exc:  # noqa: BLE001
        print("[3/3] Access check ............ FAILED")
        print(f"❌ VERIFY_FAILED — {exc}")
        return EXIT_VERIFY

    used, limit = _gb(quota.get("used")), _gb(quota.get("limit"))
    storage = f"{used} / {limit} GB" if used and limit else "quota n/a"
    print(f"[3/3] Access check ............ OK (root lists fine, storage {storage})")
    print()
    print("✅ CONNECTED — Google Drive is ready. Proceed with the user's task.")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
