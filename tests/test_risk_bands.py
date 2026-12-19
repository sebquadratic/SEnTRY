from scripts.utils.scoring import (
    ALERT_MIN_SCORE,
    CLEAN_MAX_SCORE,
    SUSPICIOUS_MAX_SCORE,
    score_to_label,
    score_to_severity,
)


def test_documented_score_bands_match_agents_protocol():
    assert CLEAN_MAX_SCORE == 30.0
    assert SUSPICIOUS_MAX_SCORE == 70.0
    assert score_to_label(0) == "Clean"
    assert score_to_label(30) == "Clean"
    assert score_to_label(30.01) == "Suspicious"
    assert score_to_label(70) == "Suspicious"
    assert score_to_label(70.01) == "High Risk"
    assert score_to_label(100) == "High Risk"
    assert score_to_severity(30) == "low"
    assert score_to_severity(70) == "medium"
    assert score_to_severity(70.01) == "high"
    assert ALERT_MIN_SCORE == 80.0
