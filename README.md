# cli-email

A minimal terminal email client built with Python + Textual.

## Features

- 📥 Inbox list (last 50 messages)
- 📖 Full message reader with HTML → plain text conversion
- ✍️  Compose new emails
- ↩️  Reply to messages with quoted body
- 🔐 Secure credential storage via system keyring

## Setup

```bash
# 1. Clone / copy the project
cd cli-email

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

On first launch you'll see a login screen. Enter your email and an **App Password**
(not your real password — see below).

## Gmail setup

1. Enable IMAP: Gmail Settings → See all settings → Forwarding and POP/IMAP → Enable IMAP
2. Create an App Password: Google Account → Security → 2-Step Verification → App Passwords
3. Use that 16-character password in the login screen

## Keyboard shortcuts

| Key | Action |
|-----|--------|
| `Enter` | Open selected message |
| `r` | Reply to open message |
| `c` | Compose new message |
| `R` | Refresh inbox |
| `Escape` / `q` | Go back / quit |
| `Ctrl+S` | Send (in compose) |

## Environment variables (optional, skip login screen)

```bash
export EMAIL=you@gmail.com
export EMAIL_PASSWORD=your-app-password
python main.py
```

## Project structure

```
cli-email/
├── main.py          # entry point
├── config.py        # server settings & credential helpers
├── requirements.txt
├── mail/
│   ├── imap.py      # fetch inbox & messages
│   └── smtp.py      # send messages
└── ui/
    ├── app.py       # Textual root app
    ├── login.py     # login screen
    ├── inbox.py     # inbox list screen
    ├── reader.py    # message reader screen
    └── compose.py   # compose / reply screen
```

## Next steps (post-MVP)

- [ ] SQLite local cache for offline access
- [ ] Folder / label navigation
- [ ] Message search
- [ ] Attachment support
- [ ] OAuth2 for Gmail / Outlook
- [ ] Conversation threading
