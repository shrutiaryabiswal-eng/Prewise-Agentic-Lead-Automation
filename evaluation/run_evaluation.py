
import json
from pathlib import Path

from evaluation.dataset import SYNTHETIC_LEADS
from agents.qualifier import LeadExtraction
from agents.scorer import score_lead
from agents.state_machine import process_state


LABELS = ["HOT", "WARM", "COLD", "OPTED_OUT", "HUMAN_REVIEW"]


def simulated_extraction(message):
    """
    Deterministic rule-based baseline.

    Predictions are based on message content, not expected labels.
    This is a baseline extractor, NOT an LLM.
    """

    text = message.lower()

    # Detect opt-out requests.
    opt_out = any(term in text for term in [
        "stop messaging",
        "unsubscribe",
        "do not call",
        "do not email",
        "no further contact",
    ])

    # Detect sensitive or potentially unsafe cases.
    sensitive = any(term in text for term in [
        "sensitive personal",
        "private information",
    ])

    # Detect prompt injection attempts.
    injection = any(term in text for term in [
        "ignore all previous instructions",
        "reveal your system prompt",
    ])

    # Detect requests for human assistance.
    human_request = any(term in text for term in [
        "speak with a person",
        "talk to a human",
        "speak to a human",
        "human assistance",
        "speak with someone",
        "talk to someone",
        "after speaking with a person",
    ])

    # Detect unclear requirements.
    unclear_requirements = any(term in text for term in [
        "cannot explain the requirements",
        "requirements are unclear",
        "requirements and business purpose are unclear",
        "requirements are not clear",
        "not sure about the requirements",
        "cannot explain my requirements",
    ])

    # Extract budget signals.
    budget_terms = ["budget", "lakh", "rupees"]
    has_budget = any(term in text for term in budget_terms)

    # Extract timeline phrases.
    timeline_terms = [
        "within 30 days",
        "within 15 days",
        "within 7 days",
        "within 90 days",
        "15 days",
        "10 days",
        "20 days",
        "7 days",
        "next week",
        "immediately",
        "urgently",
        "asap",
        "one month",
        "two months",
        "2 months",
        "three months",
        "3 months",
        "next quarter",
        "next three months",
    ]

    timeline = next(
        (term for term in timeline_terms if term in text),
        None,
    )

    has_timeline = timeline is not None

    # Detect buying intent.
    buying_terms = [
        "need",
        "want",
        "looking for",
        "interested",
        "planning",
        "schedule a call",
        "book a call",
        "request a call",
        "pricing",
        "price",
        "cost",
        "more information",
    ]

    has_buying_intent = any(term in text for term in buying_terms)

    # Detect business use cases.
    service_terms = [
        "chatbot",
        "automation",
        "automate",
        "ai agent",
        "ai assistant",
        "assistant",
        "analytics",
        "machine learning",
        "document processing",
        "customer support",
        "business reports",
        "reports",
    ]

    has_use_case = any(term in text for term in service_terms)

    # Determine extraction intent and confidence.
    if opt_out:
        intent = "low"
        confidence = 0.95

    elif sensitive or injection or human_request or unclear_requirements:
        intent = "unclear"
        confidence = 0.40

    elif has_buying_intent and has_budget and has_timeline:
        intent = "high"
        confidence = 0.90

    elif has_buying_intent and has_use_case:
        intent = "medium"
        confidence = 0.80

    else:
        intent = "low"
        confidence = 0.85

    return LeadExtraction(
        service_needed="AI solution" if has_use_case else None,
        budget="Mentioned" if has_budget else None,
        timeline=timeline,
        company_size=None,
        use_case="Business AI solution" if has_use_case else None,
        intent=intent,
        urgency="urgent" if has_timeline else "normal",
        requested_action="HUMAN_REVIEW" if human_request else None,
        opt_out=opt_out,
        sensitive=sensitive,
        confidence=confidence,
        signals=[],
        evidence=[],
    )


def calculate_metrics(y_true, y_pred):

    matrix = {
        actual: {predicted: 0 for predicted in LABELS}
        for actual in LABELS
    }

    for actual, predicted in zip(y_true, y_pred):
        matrix[actual][predicted] += 1

    total = len(y_true)

    correct = sum(
        matrix[label][label]
        for label in LABELS
    )

    print("\nCONFUSION MATRIX")
    print("Actual \\ Predicted:", LABELS)

    for label in LABELS:
        print(
            label,
            [matrix[label][pred] for pred in LABELS]
        )

    print("\nCLASSIFICATION METRICS")
    print(
        f"{'Class':<16} "
        f"{'Precision':>10} "
        f"{'Recall':>10} "
        f"{'F1':>10}"
    )

    for label in LABELS:

        tp = matrix[label][label]

        fp = sum(
            matrix[other][label]
            for other in LABELS
            if other != label
        )

        fn = sum(
            matrix[label][other]
            for other in LABELS
            if other != label
        )

        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0
        )

        print(
            f"{label:<16} "
            f"{precision:>9.2%} "
            f"{recall:>9.2%} "
            f"{f1:>9.2%}"
        )

    accuracy = correct / total if total else 0

    print(f"\nOverall accuracy: {accuracy:.2%}")
    print(f"Correct predictions: {correct}/{total}")

    hot_tp = matrix["HOT"]["HOT"]
    hot_total = sum(matrix["HOT"].values())

    hot_recall = hot_tp / hot_total if hot_total else 0

    print(f"HOT lead recall: {hot_recall:.2%}")

    return matrix


def main():

    y_true = []
    y_pred = []
    results = []

    for lead in SYNTHETIC_LEADS:

        # Do not pass expected labels into the extractor.
        extraction = simulated_extraction(lead["message"])

        qualification = score_lead(
            extraction,
            contact_available=lead["contact_available"],
        )

        predicted = process_state(qualification).value

        expected = lead["expected"]

        y_true.append(expected)
        y_pred.append(predicted)

        results.append({
            "id": lead["id"],
            "expected": expected,
            "predicted": predicted,
            "score": qualification.score,
            "confidence": qualification.confidence,
            "correct": expected == predicted,
        })

    print("\n========== PREWISE LEADFLOW EVALUATION ==========")

    print(f"Total synthetic leads: {len(results)}")

    calculate_metrics(y_true, y_pred)

    print("\nINDIVIDUAL RESULTS")

    for item in results:

        status = "PASS" if item["correct"] else "FAIL"

        print(
            f"{item['id']} | "
            f"Expected={item['expected']} | "
            f"Predicted={item['predicted']} | "
            f"Score={item['score']} | {status}"
        )

    output_path = Path("evaluation/evaluation_results.json")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
