"""Unit tests for dry-run, SMTP (Mailpit), and Telegram notification dispatchers."""

from integrations.notifications import NotificationDispatcher


def test_dry_run_records_simulated_status() -> None:
    dispatcher = NotificationDispatcher()
    res = dispatcher.send(
        channel="dry_run",
        recipient="ops@supplyshield.example.com",
        subject="Rescue Plan",
        body="Test message",
    )
    assert res["status"] == "simulated"


def test_telegram_without_token_skips_cleanly() -> None:
    dispatcher = NotificationDispatcher(telegram_bot_token=None)
    res = dispatcher.send(
        channel="telegram",
        recipient="123456",
        subject="Alert",
        body="Test",
    )
    assert res["status"] == "skipped"


def test_smtp_unreachable_returns_failed_without_raising() -> None:
    dispatcher = NotificationDispatcher(smtp_host="127.0.0.1", smtp_port=59998)
    res = dispatcher.send(
        channel="smtp",
        recipient="ops@supplyshield.example.com",
        subject="Alert",
        body="Test",
    )
    assert res["status"] == "failed"


def test_unsupported_channel_reported() -> None:
    res = NotificationDispatcher().send(
        channel="carrier_pigeon",
        recipient="x",
        subject="s",
        body="b",
    )
    assert res["status"] == "unsupported"
