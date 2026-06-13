"""
IMAP layer — fetch message list and full messages.
Uses imapclient for a nicer API over raw imaplib.
"""

from __future__ import annotations

import email
import html
from dataclasses import dataclass, field
from datetime import datetime
from email.header import decode_header
from typing import List, Optional

import html2text
import imapclient

import config


# ── Data classes ──────────────────────────────────────────────────

@dataclass
class MessageSummary:
    uid: int
    sender: str
    subject: str
    date: datetime
    is_read: bool


@dataclass
class Message:
    uid: int
    sender: str
    recipients: List[str]
    subject: str
    date: datetime
    body: str                     # always plain text
    reply_to: Optional[str] = None


# ── Helpers ───────────────────────────────────────────────────────

def _decode_str(raw) -> str:
    """Decode an RFC-2047-encoded header string."""
    if raw is None:
        return ""
    parts = decode_header(str(raw))
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return " ".join(decoded)


def _html_to_text(html_content: str) -> str:
    h = html2text.HTML2Text()
    h.ignore_links = False
    h.ignore_images = True
    h.body_width = 0          # no forced line-wrap
    return h.handle(html_content)


def _get_body(msg: email.message.Message) -> str:
    """Extract plain-text body, converting HTML if necessary."""
    plain = None
    html_body = None

    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            cd = str(part.get("Content-Disposition", ""))
            if "attachment" in cd:
                continue
            charset = part.get_content_charset() or "utf-8"
            if ct == "text/plain" and plain is None:
                plain = part.get_payload(decode=True).decode(charset, errors="replace")
            elif ct == "text/html" and html_body is None:
                html_body = part.get_payload(decode=True).decode(charset, errors="replace")
    else:
        charset = msg.get_content_charset() or "utf-8"
        payload = msg.get_payload(decode=True).decode(charset, errors="replace")
        if msg.get_content_type() == "text/html":
            html_body = payload
        else:
            plain = payload

    if plain:
        return plain
    if html_body:
        return _html_to_text(html_body)
    return "(no body)"


# ── Client ────────────────────────────────────────────────────────

class IMAPClient:
    def __init__(self) -> None:
        self._client: Optional[imapclient.IMAPClient] = None

    # ── connection ────────────────────────────────────────────────

    def connect(self) -> None:
        self._client = imapclient.IMAPClient(
            config.IMAP_HOST,
            port=config.IMAP_PORT,
            ssl=True,
        )
        self._client.login(config.EMAIL, config.get_password())

    def disconnect(self) -> None:
        if self._client:
            try:
                self._client.logout()
            except Exception:
                pass
            self._client = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, *_):
        self.disconnect()

    # ── mailbox ───────────────────────────────────────────────────

    def list_folders(self) -> List[str]:
        folders = self._client.list_folders()
        return [f[2] for f in folders]

    def select_folder(self, folder: str = "INBOX") -> None:
        self._client.select_folder(folder)

    # ── message list ──────────────────────────────────────────────

    def fetch_summaries(
        self,
        folder: str = "INBOX",
        count: int = config.INBOX_FETCH_COUNT,
    ) -> List[MessageSummary]:
        self.select_folder(folder)
        all_uids = self._client.search(["ALL"])
        uids = all_uids[-count:]          # most recent N

        if not uids:
            return []

        data = self._client.fetch(
            uids,
            ["FLAGS", "ENVELOPE"],
        )

        summaries = []
        for uid, item in data.items():
            env = item.get(b"ENVELOPE")
            if env is None:
                continue

            flags = item.get(b"FLAGS", [])
            is_read = b"\\Seen" in flags

            # sender
            if env.from_:
                f = env.from_[0]
                name = _decode_str(f.name.decode() if f.name else "")
                addr = f"{f.mailbox.decode()}@{f.host.decode()}"
                sender = f"{name} <{addr}>" if name else addr
            else:
                sender = "unknown"

            # subject
            subject = _decode_str(
                env.subject.decode(errors="replace") if env.subject else "(no subject)"
            )

            # date
            try:
                date = env.date or datetime.now()
            except Exception:
                date = datetime.now()

            summaries.append(
                MessageSummary(uid=uid, sender=sender, subject=subject, date=date, is_read=is_read)
            )

        return list(reversed(summaries))  # newest first

    # ── full message ──────────────────────────────────────────────

    def fetch_message(self, uid: int) -> Message:
        data = self._client.fetch([uid], ["RFC822"])
        raw = data[uid][b"RFC822"]
        msg = email.message_from_bytes(raw)

        sender = _decode_str(msg.get("From", ""))
        subject = _decode_str(msg.get("Subject", "(no subject)"))
        reply_to = msg.get("Reply-To") or msg.get("From", "")
        recipients = [r.strip() for r in msg.get("To", "").split(",")]

        try:
            date = email.utils.parsedate_to_datetime(msg.get("Date", ""))
        except Exception:
            date = datetime.now()

        body = _get_body(msg)

        # mark as read
        self._client.add_flags([uid], [imapclient.SEEN])

        return Message(
            uid=uid,
            sender=sender,
            recipients=recipients,
            subject=subject,
            date=date,
            body=body,
            reply_to=reply_to,
        )
