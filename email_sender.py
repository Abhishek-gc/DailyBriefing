"""
email_sender.py — Send the daily briefing via Gmail SMTP (App Password).

Required environment variables:
  GMAIL_USER      — your Gmail address  e.g. you@gmail.com
  GMAIL_APP_PASS  — 16-char Gmail App Password (not your normal password)
  RECIPIENT_EMAIL — where to send the email (can be same as GMAIL_USER)
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email(subject: str, html_body: str, plain_body: str) -> None:
    """
    Send the daily briefing email via Gmail SMTP with TLS.
    All images are already embedded as base64 inside html_body.
    """
    sender   = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_APP_PASS"]
    recipient = os.environ.get("RECIPIENT_EMAIL", sender)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"Daily Market Briefing <{sender}>"
    msg["To"]      = recipient

    # Plain text first (fallback for simple clients)
    msg.attach(MIMEText(plain_body, "plain", "utf-8"))
    # HTML second (preferred by modern clients)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    print(f"📧 Sending to {recipient} …")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipient, msg.as_string())
    print("✅ Email sent.")


if __name__ == "__main__":
    # Smoke-test: send a simple ping
    send_email(
        subject="🔔 Briefing System Test",
        html_body="<p>Test email from Daily Market Briefing pipeline.</p>",
        plain_body="Test email from Daily Market Briefing pipeline.",
    )
