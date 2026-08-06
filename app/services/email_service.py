from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

from app.core.config import settings
from app.exceptions import EmailSendingException


def send_email_with_attachment(
    recipients: list[str],
    *,
    subject: str,
    body: str,
    attachment_path: str | Path,
    smtp_host: str | None = None,
    smtp_port: int | None = None,
    sender: str | None = None,
    username: str | None = None,
    password: str | None = None,
    use_tls: bool | None = None,
    use_ssl: bool | None = None,
) -> None:
    """Send a generated report attachment using environment-backed SMTP settings."""
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender or settings.SMTP_SENDER
    message["To"] = ", ".join(recipients)
    message.set_content(body)

    attachment = Path(attachment_path)
    if attachment.exists():
        message.add_attachment(
            attachment.read_bytes(),
            maintype="application",
            subtype="octet-stream",
            filename=attachment.name,
        )

    smtp_host = smtp_host or settings.SMTP_HOST
    smtp_port = smtp_port or settings.SMTP_PORT
    use_tls = settings.SMTP_USE_TLS if use_tls is None else use_tls
    use_ssl = settings.SMTP_USE_SSL if use_ssl is None else use_ssl
    username = username or settings.SMTP_USERNAME
    password = password or settings.SMTP_PASSWORD

    try:
        if use_ssl:
            with smtplib.SMTP_SSL(smtp_host, smtp_port) as smtp:
                if username and password:
                    smtp.login(username, password)
                smtp.send_message(message)
            return

        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            if use_tls:
                smtp.starttls()
            if username and password:
                smtp.login(username, password)
            smtp.send_message(message)
    except (smtplib.SMTPException, OSError) as exc:
        raise EmailSendingException(
            f"Failed to send email via {smtp_host}:{smtp_port}. {exc}"
        ) from exc
