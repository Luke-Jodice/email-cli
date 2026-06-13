"""
Compose screen — write and send new emails or replies.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Label, Static, TextArea
from textual.containers import Horizontal, Vertical
from textual import work
from textual.worker import Worker, WorkerState

import mail.smtp as smtp


class ComposeScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Cancel"),
        ("ctrl+s", "send", "Send"),
    ]

    CSS = """
    #compose-box {
        height: 1fr;
        padding: 1 2;
    }
    Label {
        height: 1;
        margin-top: 1;
        color: $text-muted;
    }
    Input {
        margin-bottom: 0;
    }
    #body-area {
        height: 1fr;
        margin-top: 1;
        border: round $primary;
    }
    #actions {
        height: 3;
        align: right middle;
        padding-right: 1;
    }
    #status {
        height: 1;
        color: $success;
        padding: 0 2;
    }
    #error {
        height: 1;
        color: $error;
        padding: 0 2;
    }
    """

    def __init__(
        self,
        prefill_to: str = "",
        prefill_subject: str = "",
        quote_body: str = "",
        original_sender: str = "",
    ) -> None:
        super().__init__()
        self._prefill_to = prefill_to
        self._prefill_subject = prefill_subject
        self._quote_body = quote_body
        self._original_sender = original_sender

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="compose-box"):
            yield Label("To")
            yield Input(value=self._prefill_to, placeholder="recipient@example.com", id="to")
            yield Label("Subject")
            yield Input(value=self._prefill_subject, placeholder="Subject", id="subject")
            yield Label("Message  (Ctrl+S to send)")
            body_placeholder = self._make_quoted_body()
            yield TextArea(body_placeholder, id="body-area")
        with Horizontal(id="actions"):
            yield Static("", id="error")
            yield Static("", id="status")
            yield Button("Cancel", variant="default", id="cancel")
            yield Button("Send  Ctrl+S", variant="primary", id="send")
        yield Footer()

    def _make_quoted_body(self) -> str:
        if self._quote_body:
            quoted = smtp.make_reply_body(self._original_sender, self._quote_body, "")
            return "\n\n" + quoted
        return ""

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "send":
            self.action_send()
        elif event.button.id == "cancel":
            self.app.pop_screen()

    def action_send(self) -> None:
        to_val = self.query_one("#to", Input).value.strip()
        subject_val = self.query_one("#subject", Input).value.strip()
        body_val = self.query_one("#body-area", TextArea).text.strip()

        error = self.query_one("#error", Static)
        status = self.query_one("#status", Static)

        if not to_val:
            error.update("Recipient required.")
            return
        if not body_val:
            error.update("Message body is empty.")
            return

        error.update("")
        status.update("Sending…")
        self._send(to_val, subject_val, body_val)

    @work(exclusive=True, thread=True)
    def _send(self, to: str, subject: str, body: str) -> None:
        recipients = [r.strip() for r in to.split(",")]
        smtp.send(recipients, subject, body)

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state == WorkerState.SUCCESS:
            self.query_one("#status", Static).update("✓ Sent!")
            self.set_timer(1.5, self.app.pop_screen)
        elif event.state == WorkerState.ERROR:
            self.query_one("#status", Static).update("")
            self.query_one("#error", Static).update(f"Failed: {event.worker.error}")
