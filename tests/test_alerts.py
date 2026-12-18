from datetime import datetime, timedelta, timezone

from scripts.utils.alerts import AlertDeduplicator, should_send_notification
from scripts.utils.io import read_json_file, write_json


def test_alert_threshold_requires_score_at_least_80():
    assert should_send_notification(79.9) is False
    assert should_send_notification(80.0) is True


def test_deduplicator_suppresses_repeat_alert_within_ttl(tmp_path):
    state_file = tmp_path / "already_alerted.json"
    deduper = AlertDeduplicator(str(state_file))

    assert deduper.is_new_alert("prompt_injection", "msg-0001", "high") is True
    assert deduper.is_new_alert("prompt_injection", "msg-0001", "high") is False


def test_deduplicator_realerts_after_ttl(tmp_path):
    state_file = tmp_path / "already_alerted.json"
    stale = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
    deduper = AlertDeduplicator(str(state_file))
    assert deduper.is_new_alert("money_laundering", "addr-0002", "high") is True
    stored = read_json_file(str(state_file), {})
    write_json(str(state_file), {key: stale for key in stored})

    reloaded = AlertDeduplicator(str(state_file))
    assert reloaded.is_new_alert("money_laundering", "addr-0002", "high") is True
