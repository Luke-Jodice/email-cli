"""
SMTP layer — compose and send messages.
"""

from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Optional

import config


def send(
    to: List[str],
    subject: str,
    body: str,
    reply_to_msg_id: Optional[str] = None,
    cc: Optional[List[str]] = None,
) -> None:
    """
    Send a plain-text email via SMTP + STARTTLS.

    Args:
        to: List of recipient addresses.
        subject: Email subject line.
        body: Plain-text body.
        reply_to_msg_id: Message-ID to thread the reply against (optional).
        cc: CC recipients (optional).
    """
    msg = MIMEMultipart()
    msg["From"] = (
        f"{config.DISPLAY_NAME} <{config.EMAIL}>"
        if config.DISPLAY_NAME
        else config.EMAIL
    )
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject

    if cc:
        msg["Cc"] = ", ".join(cc)

    if reply_to_msg_id:
        msg["In-Reply-To"] = reply_to_msg_id
        msg["References"] = reply_to_msg_id

    msg.attach(MIMEText(body, "plain", "utf-8"))

    all_recipients = to + (cc or [])

    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(config.EMAIL, config.get_password())
        server.sendmail(config.EMAIL, all_recipients, msg.as_string())


def make_reply_body(original_sender: str, original_body: str, reply_text: str) -> str:
    """Prepend user reply above a quoted original message."""
    quoted = "\n".join(f"> {line}" for line in original_body.splitlines())
    return f"{reply_text}\n\n--- Original message from {original_sender} ---\n{quoted}"
