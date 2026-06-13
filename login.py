"""
Login screen — collects credentials the first time.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static
from textual.containers import Center, Vertical

import config
from imap import IMAPClient
from inbox import InboxScreen


class LoginScreen(Screen):
    CSS = """
    LoginScreen {
        align: center middle;
    }
    #login-box {
        width: 60;
        border: round $primary;
        padding: 2 4;
    }
    Label {
        margin-top: 1;
    }
    Input {
        margin-bottom: 1;
    }
    #error {
        color: $error;
        height: 1;
    }
    """

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="login-box"):
                yield Static("📬  CLI Email", id="title")
                yield Label("Email address")
                yield Input(placeholder="you@gmail.com", id="email")
                yield Label("App password")
                yield Input(placeholder="xxxx xxxx xxxx xxxx", password=True, id="password")
                yield Button("Connect", variant="primary", id="connect")
                yield Static("", id="error")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "connect":
            self._try_login()

    def on_input_submitted(self, _) -> None:
        self._try_login()

    def _try_login(self) -> None:
        email_val = self.query_one("#email", Input).value.strip()
        password_val = self.query_one("#password", Input).value.strip()
        error_label = self.query_one("#error", Static)

        if not email_val or not password_val:
            error_label.update("Please enter both email and password.")
            return

        config.EMAIL = email_val
        error_label.update("Connecting…")

        try:
            imap = IMAPClient()
            imap.connect()
            config.save_password(email_val, password_val)
            self.app.push_screen(InboxScreen(imap))
        except Exception as exc:
            error_label.update(f"Login failed: {exc}")
