"""
Inbox screen — scrollable list of message summaries.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Header, Label, LoadingIndicator
from textual.worker import Worker, WorkerState
from textual import work

from imap import IMAPClient, MessageSummary
from typing import List


class InboxScreen(Screen):
    BINDINGS = [
        ("r", "refresh", "Refresh"),
        ("c", "compose", "Compose"),
        ("q", "app.quit", "Quit"),
        ("enter", "open_message", "Open"),
    ]

    CSS = """
    #status {
        height: 1;
        background: $boost;
        padding: 0 1;
        color: $text-muted;
    }
    DataTable {
        height: 1fr;
    }
    """

    def __init__(self, imap: IMAPClient) -> None:
        super().__init__()
        self.imap = imap
        self._summaries: List[MessageSummary] = []

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Label("Loading inbox…", id="status")
        yield DataTable(id="inbox-table", cursor_type="row", zebra_stripes=True)
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#inbox-table", DataTable)
        table.add_columns("  ", "From", "Subject", "Date")
        self._load_inbox()

    @work(exclusive=True, thread=True)
    def _load_inbox(self) -> List[MessageSummary]:
        self.imap.connect()
        summaries = self.imap.fetch_summaries()
        return summaries

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state == WorkerState.SUCCESS:
            self._summaries = event.worker.result or []
            self._populate_table()
            self.query_one("#status", Label).update(
                f"{len(self._summaries)} messages  •  press Enter to open  •  c to compose"
            )
        elif event.state == WorkerState.ERROR:
            self.query_one("#status", Label).update(
                f"Error: {event.worker.error}"
            )

    def _populate_table(self) -> None:
        table = self.query_one("#inbox-table", DataTable)
        table.clear()
        for s in self._summaries:
            unread_marker = "●" if not s.is_read else " "
            date_str = s.date.strftime("%b %d %H:%M") if s.date else ""
            sender = s.sender[:35] + "…" if len(s.sender) > 36 else s.sender
            subject = s.subject[:60] + "…" if len(s.subject) > 61 else s.subject
            table.add_row(unread_marker, sender, subject, date_str, key=str(s.uid))

    def action_refresh(self) -> None:
        self.query_one("#status", Label).update("Refreshing…")
        self.query_one("#inbox-table", DataTable).clear()
        self._load_inbox()

    def action_open_message(self) -> None:
        table = self.query_one("#inbox-table", DataTable)
        if table.cursor_row is None:
            return
        row_key = table.get_row_at(table.cursor_row)
        # find matching summary via cursor
        cursor_row = table.cursor_row
        if cursor_row < len(self._summaries):
            summary = self._summaries[cursor_row]
            from reader import ReaderScreen
            self.app.push_screen(ReaderScreen(self.imap, summary.uid, summary.subject))

    def action_compose(self) -> None:
        from compose import ComposeScreen
        self.app.push_screen(ComposeScreen())

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self.action_open_message()
