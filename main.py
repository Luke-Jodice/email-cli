#!/usr/bin/env python3
"""
cli-email — a minimal terminal email client.
 
Usage:
    python main.py
 
Environment variables (alternative to the login screen):
    EMAIL           your email address
    EMAIL_PASSWORD  your app password
    IMAP_HOST       IMAP server  (default: imap.gmail.com)
    SMTP_HOST       SMTP server  (default: smtp.gmail.com)
"""
 
import sys
import os
 
# Ensure the project root is on the path regardless of where Python is invoked from
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
 
from app import EmailApp
 
if __name__ == "__main__":
    EmailApp().run()
 