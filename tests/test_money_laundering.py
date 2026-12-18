from scripts.modules.money_laundering import MoneyLaunderingDetector


def test_mixer_contact_scores_above_clean_counterparty():
    detector = MoneyLaunderingDetector()
    clean = detector.score_address(
        {
            "address": "0xaB3f...221C",
            "fan_out": "Low",
            "burst_activity": False,
            "mixer_contact": False,
        }
    )
    mixer = detector.score_address(
        {
            "address": "0xDEAD...BEEF",
            "fan_out": "Very High",
            "burst_activity": True,
            "mixer_contact": True,
        }
    )

    assert clean["risk_score"] < mixer["risk_score"]
    assert clean["label"] == "Clean"
    assert mixer["label"] == "High Risk"
    assert "direct mixer contact" in mixer["reason_codes"]
