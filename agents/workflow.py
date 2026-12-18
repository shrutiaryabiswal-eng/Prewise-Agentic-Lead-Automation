
import time

from agents.qualifier import extract_lead
from agents.scorer import score_lead
from agents.state_machine import process_state


def select_route(state):
    """Choose an action based on the validated state."""

    routes = {
        "HOT": {
            "action": "BOOK_CONSULTATION",
            "description": "Eligible for consultation booking",
            "outreach_allowed": True
        },
        "WARM": {
            "action": "SCHEDULE_FOLLOW_UP",
            "description": "Add to follow-up queue",
            "outreach_allowed": True
        },
        "COLD": {
            "action": "ADD_TO_NURTURE",
            "description": "Add to nurture queue",
            "outreach_allowed": True
        },
        "HUMAN_REVIEW": {
            "action": "MANUAL_REVIEW",
            "description": "Send for human assessment",
            "outreach_allowed": False
        },
        "OPTED_OUT": {
            "action": "SUPPRESS_OUTREACH",
            "description": "Do not contact this person",
            "outreach_allowed": False
        }
    }

    return routes[state.value]


def process_lead(message, source="website", contact_available=False):
    """Run the complete lead qualification workflow."""

    started_at = time.perf_counter()

    # Stage 1: AI extraction
    extraction = extract_lead(
        message=message,
        source=source
    )

    # Stage 2: Deterministic Python scoring
    score = score_lead(
        extraction=extraction,
        contact_available=contact_available
    )

    # Stage 3: Enforced state transition
    final_state = process_state(score)

    # Stage 4: Route selection
    route = select_route(final_state)

    elapsed_ms = round(
        (time.perf_counter() - started_at) * 1000,
        2
    )

    return {
        "source": source,
        "extraction": extraction.model_dump(),
        "qualification": score.to_dict(),
        "final_state": final_state.value,
        "routing": route,
        "processing_time_ms": elapsed_ms,
        "execution_status": "SUCCESS"
    }
