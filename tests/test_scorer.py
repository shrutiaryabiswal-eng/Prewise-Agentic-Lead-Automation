from agents.qualifier import LeadExtraction
from agents.scorer import score_lead


def make_extraction(**overrides):
    data = {
        "service_needed": "AI chatbot",
        "budget": "2 lakh",
        "timeline": "Immediately",
        "company_size": "Small business",
        "use_case": "Customer support automation",
        "intent": "high",
        "urgency": "urgent",
        "requested_action": "Arrange consultation",
        "opt_out": False,
        "sensitive": False,
        "confidence": 0.95,
        "signals": ["founder"],
        "evidence": ["I am the founder"],
    }
    data.update(overrides)
    return LeadExtraction(**data)


def test_hot_lead():
    result = score_lead(
        make_extraction(),
        contact_available=True
    )
    assert result.category == "HOT"
    assert result.score == 100


def test_warm_lead():
    result = score_lead(
        make_extraction(
            intent="medium",
            timeline="within 90 days",
            budget=None,
            use_case=None,
            signals=[],
            evidence=[],
        ),
        contact_available=True
    )
    assert result.category == "WARM"


def test_cold_lead():
    result = score_lead(
        make_extraction(
            intent="low",
            timeline=None,
            budget=None,
            use_case=None,
            signals=[],
            evidence=[],
            confidence=0.95,
        ),
        contact_available=False
    )
    assert result.category == "COLD"


def test_opt_out_suppresses_outreach():
    result = score_lead(
        make_extraction(opt_out=True),
        contact_available=True
    )
    assert result.category == "OPT_OUT"
    assert result.opt_out is True


def test_sensitive_lead_requires_human_review():
    result = score_lead(
        make_extraction(sensitive=True),
        contact_available=True
    )
    assert result.category == "HUMAN_REVIEW"
    assert result.requires_human_review is True


def test_low_confidence_requires_human_review():
    result = score_lead(
        make_extraction(confidence=0.40),
        contact_available=True
    )
    assert result.category == "HUMAN_REVIEW"
    assert result.requires_human_review is True
