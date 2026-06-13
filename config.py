import os
import keyring

# ── Server settings ──────────────────────────────────────────────
IMAP_HOST = os.environ.get("IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.environ.get("IMAP_PORT", 993))

SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))

# ── Identity ─────────────────────────────────────────────────────
EMAIL = os.environ.get("EMAIL", "")          # set via env or keyring
DISPLAY_NAME = os.environ.get("DISPLAY_NAME", "")

# ── Keyring helpers ───────────────────────────────────────────────
SERVICE = "cli-email"

def get_password() -> str:
    """Return stored app-password, or fall back to env var."""
    stored = keyring.get_password(SERVICE, EMAIL)
    if stored:
        return stored
    return os.environ.get("EMAIL_PASSWORD", "")

def save_password(email: str, password: str) -> None:
    keyring.set_password(SERVICE, email, password)

# ── Fetch settings ────────────────────────────────────────────────
INBOX_FETCH_COUNT = 50   # messages to load on startup
