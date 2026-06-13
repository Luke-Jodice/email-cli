"""
Message reader screen — displays a full email with scroll support.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, Static, ScrollableContainer
from textual.worker import Worker, WorkerState
from textual import work
from textual.containers import Vertical

from imap import IMAPClient, Message


class ReaderScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Back"),
        ("r", "reply", "Reply"),
        ("q", "app.pop_screen", "Back"),
    ]

    CSS = """
    #header-box {
        height: auto;
        background: $boost;
        padding: 1 2;
        border-bottom: solid $primary;
    }
    #header-box Label {
        height: 1;
    }
    #body-scroll {
        height: 1fr;
        padding: 1 2;
    }
    #body {
        width: 100%;
    }
    .meta-label {
        color: $text-muted;
    }
    """

    def __init__(self, imap: IMAPClient, uid: int, subject: str) -> None:
        super().__init__()
        self.imap = imap
        self.uid = uid
        self.subject = subject
        self._message: Message | None = None

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="header-box"):
            yield Label(f"Subject: {self.subject}")
            yield Label("From: loading…", id="from-label", classes="meta-label")
            yield Label("Date: …", id="date-label", classes="meta-label")
        with ScrollableContainer(id="body-scroll"):
            yield Static("Loading…", id="body")
        yield Footer()

    def on_mount(self) -> None:
        self._fetch_message()

    @work(exclusive=True, thread=True)
    def _fetch_message(self) -> Message:
        return self.imap.fetch_message(self.uid)

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state == WorkerState.SUCCESS:
            self._message = event.worker.result
            msg = self._message
            self.query_one("#from-label", Label).update(f"From: {msg.sender}")
            date_str = msg.date.strftime("%A, %B %d %Y  %H:%M") if msg.date else ""
            self.query_one("#date-label", Label).update(f"Date: {date_str}")
            self.query_one("#body", Static).update(msg.body)
        elif event.state == WorkerState.ERROR:
            self.query_one("#body", Static).update(f"Error loading message: {event.worker.error}")

    def action_reply(self) -> None:
        if self._message is None:
            return
        from compose import ComposeScreen
        reply_to = self._message.reply_to or self._message.sender
        subject = self._message.subject
        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"
        self.app.push_screen(
            ComposeScreen(
                prefill_to=reply_to,
                prefill_subject=subject,
                quote_body=self._message.body,
                original_sender=self._message.sender,
            )
        )
