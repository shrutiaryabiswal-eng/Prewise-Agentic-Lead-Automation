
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

    score = 0
    reasons = []

    # Buying intent
    if extraction.intent == "high":
        score += 20
        reasons.append("Clear buying intent: +20")
    elif extraction.intent == "medium":
        score += 10
        reasons.append("Moderate buying intent: +10")

    # Budget information
    if extraction.budget:
        score += 15
        reasons.append("Budget information provided: +15")

    # Timeline
    timeline = (extraction.timeline or "").lower()

    if any(term in timeline for term in [
        "immediately", "within 7 days", "1 week", "7 days"
    ]):
        score += 25
        reasons.append("Very short project timeline: +25")

    elif any(term in timeline for term in [
        "within 30 days", "30 days", "1 month", "this month"
    ]):
        score += 25
        reasons.append("Project expected within 30 days: +25")

    elif any(term in timeline for term in [
        "within 90 days", "3 months", "this quarter"
    ]):
        score += 15
        reasons.append("Project expected within 90 days: +15")

    # Specific use case
    if extraction.use_case:
        score += 15
        reasons.append("Specific business use case: +15")

    # Decision-maker evidence
    decision_terms = [
        "founder", "owner", "director", "decision maker",
        "decision-maker", "ceo"
    ]

    evidence_text = " ".join(
        extraction.evidence + extraction.signals
    ).lower()

    if any(term in evidence_text for term in decision_terms):
        score += 10
        reasons.append("Decision-maker evidence: +10")

    # Contact information
    if contact_available:
        score += 15
        reasons.append("Contact information available: +15")

    score = min(score, 100)

    # Opt-out takes priority over every other decision.
    if extraction.opt_out:
        return LeadScore(
            score=score,
            category="OPT_OUT",
            reasons=reasons + ["Contact requested no further outreach"],
            confidence=extraction.confidence,
            requires_human_review=False,
            opt_out=True
        )

    # Sensitive data or low confidence needs human review.
    if extraction.sensitive or extraction.confidence < 0.65:
        return LeadScore(
            score=score,
            category="HUMAN_REVIEW",
            reasons=reasons + ["Human review required"],
            confidence=extraction.confidence,
            requires_human_review=True,
            opt_out=False
        )

    # Deterministic classification.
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
