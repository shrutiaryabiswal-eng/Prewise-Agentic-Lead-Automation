
from dataclasses import dataclass, asdict

from agents.qualifier import LeadExtraction


@dataclass
class LeadScore:
    score: int
    category: str
    reasons: list[str]
    confidence: float
    requires_human_review: bool
    opt_out: bool

    def to_dict(self):
        return asdict(self)


def score_lead(
    extraction: LeadExtraction,
    contact_available: bool = False
) -> LeadScore:
    """
    Explainable lead scoring.

    Maximum possible score: 100.
    Opt-out and sensitive-data decisions override lead temperature.
    """

    score = 0
    reasons = []

    # 1. Buying intent: maximum 20
    if extraction.intent == "high":
        score += 20
        reasons.append("Clear buying intent: +20")
    elif extraction.intent == "medium":
        score += 10
        reasons.append("Moderate buying intent: +10")

    # 2. Budget: maximum 15
    if extraction.budget:
        score += 15
        reasons.append("Budget information provided: +15")

        # 3. Timeline: maximum 25
    timeline = (extraction.timeline or "").lower()

    if any(term in timeline for term in [
        "immediately", "asap", "urgent",
        "within 7 days", "1 week", "7 days",
        "next week"
    ]):
        score += 25
        reasons.append("Immediate project timeline: +25")

    elif any(term in timeline for term in [
        "within 30 days", "30 days",
        "1 month", "one month", "this month",
        "15 days", "10 days", "20 days"
    ]):
        score += 20
        reasons.append("Project expected within 30 days: +20")

    elif any(term in timeline for term in [
        "within 90 days", "3 months",
        "this quarter", "next quarter",
        "within two months", "two months",
        "next three months", "next 3 months"
    ]):
        score += 10
        reasons.append("Project expected within 90 days: +10")

    # 4. Specific use case: maximum 15
    if extraction.use_case:
        score += 15
        reasons.append("Specific business use case: +15")

    # 5. Decision-maker evidence: maximum 10
    decision_terms = [
        "founder", "owner", "director",
        "decision maker", "decision-maker", "ceo"
    ]

    evidence_text = " ".join(
        extraction.evidence + extraction.signals
    ).lower()

    if any(term in evidence_text for term in decision_terms):
        score += 10
        reasons.append("Decision-maker evidence: +10")

    # 6. Contact availability: maximum 15
    if contact_available:
        score += 15
        reasons.append("Contact information available: +15")

    score = min(score, 100)

    # Opt-out always suppresses outreach.
    if extraction.opt_out:
        return LeadScore(
            score=score,
            category="OPT_OUT",
            reasons=reasons + [
                "Contact requested no further outreach"
            ],
            confidence=extraction.confidence,
            requires_human_review=False,
            opt_out=True
        )

    # Sensitive requests and uncertain extraction go to a human.
    review_reasons = []

    if extraction.sensitive:
        review_reasons.append("Sensitive information requires review")

    if extraction.confidence < 0.65:
        review_reasons.append("Low extraction confidence")

    if review_reasons:
        return LeadScore(
            score=score,
            category="HUMAN_REVIEW",
            reasons=reasons + review_reasons,
            confidence=extraction.confidence,
            requires_human_review=True,
            opt_out=False
        )

    # Final temperature classification.
    if score >= 70:
        category = "HOT"
    elif score >= 35:
        category = "WARM"
    else:
        category = "COLD"

    return LeadScore(
        score=score,
        category=category,
        reasons=reasons,
        confidence=extraction.confidence,
        requires_human_review=False,
        opt_out=False
    )
