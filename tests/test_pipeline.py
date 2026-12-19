import json
from pathlib import Path

from scripts.run_monitor import run_monitor

REQUIRED_OUTPUTS = (
    "summary.json",
    "latest-alerts.json",
    "transaction-anomaly.json",
    "behavior-manipulation.json",
    "prompt-injection.json",
    "money-laundering.json",
)


def test_pipeline_writes_module_json_and_dedups_stable_alerts(tmp_path):
    output_dir = tmp_path / "data"
    state_dir = tmp_path / "state"

    first = run_monitor(str(output_dir), str(state_dir), use_demo_data=True)
    assert first["status"] == "success"
    for name in REQUIRED_OUTPUTS:
        path = output_dir / name
        assert path.is_file(), name
        payload = json.loads(path.read_text())
        assert payload

    summary = json.loads((output_dir / "summary.json").read_text())
    assert summary["scan_status"] == "ok"
    assert {module["key"] for module in summary["modules"]} == {
        "transaction_anomaly",
        "behavior_manipulation",
        "prompt_injection",
        "money_laundering",
    }

    injection = json.loads((output_dir / "prompt-injection.json").read_text())
    scores = {item["id"]: item for item in injection["items"]}
    assert scores["msg-0001"]["risk_score"] > scores["msg-0002"]["risk_score"]
    assert "prompt_injection" in scores["msg-0001"]["triggered_patterns"]

    aml = json.loads((output_dir / "money-laundering.json").read_text())
    aml_scores = {item["id"]: item for item in aml["items"]}
    assert aml_scores["addr-0002"]["risk_score"] > aml_scores["addr-0000"]["risk_score"]

    first_alerts = json.loads((output_dir / "latest-alerts.json").read_text())
    for alert in first_alerts["alerts"]:
        assert alert["score"] >= 80

    second = run_monitor(str(output_dir), str(state_dir), use_demo_data=True)
    assert second["status"] == "success"
    second_alerts = json.loads((output_dir / "latest-alerts.json").read_text())
    stable_modules = {"prompt_injection", "money_laundering"}
    first_stable = {
        (alert["module"], alert["id"].rsplit("-", 1)[0])
        for alert in first_alerts["alerts"]
        if alert["module"] in stable_modules
    }
    second_stable = {
        (alert["module"], alert["id"].rsplit("-", 1)[0])
        for alert in second_alerts["alerts"]
        if alert["module"] in stable_modules
    }
    assert first_stable
    assert second_stable.isdisjoint(first_stable)
    assert Path(state_dir / "already_alerted.json").is_file()
