"""
Root Textual application — owns the IMAP connection and screen stack.
"""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header

from imap import IMAPClient
from inbox import InboxScreen
from login import LoginScreen


class EmailApp(App):
    """CLI Email client."""

    CSS = """
    Screen {
        background: $surface;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.imap = IMAPClient()

    def on_mount(self) -> None:
        import config
        if config.EMAIL and config.get_password():
            self.push_screen(InboxScreen(self.imap))
        else:
            self.push_screen(LoginScreen())

    def on_unmount(self) -> None:
        self.imap.disconnect()
