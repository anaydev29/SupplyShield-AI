"""Zero-cost notification adapters: dry-run log, Mailpit SMTP, and Telegram Bot API."""

import json
import smtplib
import urllib.request
from email.message import EmailMessage
from typing import Any


class NotificationDispatcher:
    """Dispatch approved rescue alerts safely without throwing on external failures."""

    def __init__(
        self,
        *,
        smtp_host: str = "localhost",
        smtp_port: int = 1025,
        smtp_from: str = "alerts@supplyshield.local",
        telegram_bot_token: str | None = None,
    ) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_from = smtp_from
        self.telegram_bot_token = telegram_bot_token

    def send(
        self,
        *,
        channel: str,
        recipient: str,
        subject: str,
        body: str,
    ) -> dict[str, Any]:
        """Deliver via `dry_run`, `smtp` (Mailpit), or `telegram` (free Bot API)."""
        if channel == "dry_run":
            return {"channel": "dry_run", "status": "simulated", "detail": "Recorded locally only"}

        if channel == "smtp":
            msg = EmailMessage()
            msg["From"] = self.smtp_from
            msg["To"] = recipient
            msg["Subject"] = subject
            msg.set_content(body)
            try:
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=5) as server:
                    server.send_message(msg)
                return {"channel": "smtp", "status": "sent", "detail": f"SMTP {self.smtp_host}"}
            except Exception as exc:
                return {"channel": "smtp", "status": "failed", "detail": str(exc)}

        if channel == "telegram":
            if not self.telegram_bot_token:
                return {
                    "channel": "telegram",
                    "status": "skipped",
                    "detail": "TELEGRAM_BOT_TOKEN not configured",
                }
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            data = json.dumps({"chat_id": recipient, "text": f"{subject}\n\n{body}"}).encode(
                "utf-8"
            )
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=6) as resp:
                    return {
                        "channel": "telegram",
                        "status": "sent" if resp.status == 200 else "failed",
                        "detail": f"HTTP {resp.status}",
                    }
            except Exception as exc:
                return {"channel": "telegram", "status": "failed", "detail": str(exc)}

        return {"channel": channel, "status": "unsupported", "detail": f"Unknown channel {channel}"}
