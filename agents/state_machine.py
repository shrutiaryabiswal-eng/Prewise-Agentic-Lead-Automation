from enum import Enum

from agents.scorer import LeadScore


class LeadState(str, Enum):
    NEW = "NEW"
    QUALIFIED = "QUALIFIED"
    HOT = "HOT"
    WARM = "WARM"
    COLD = "COLD"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    OPTED_OUT = "OPTED_OUT"


ALLOWED_TRANSITIONS = {
    LeadState.NEW: {
        LeadState.QUALIFIED,
    },
    LeadState.QUALIFIED: {
        LeadState.HOT,
        LeadState.WARM,
        LeadState.COLD,
        LeadState.HUMAN_REVIEW,
        LeadState.OPTED_OUT,
    },
}


def transition(
    current_state: LeadState,
    next_state: LeadState
) -> LeadState:
    allowed = ALLOWED_TRANSITIONS.get(current_state, set())

    if next_state not in allowed:
        raise ValueError(
            f"Invalid transition: {current_state.value} "
            f"-> {next_state.value}"
        )

    return next_state


def determine_next_state(score: LeadScore) -> LeadState:
    if score.opt_out:
        return LeadState.OPTED_OUT

    if score.requires_human_review:
        return LeadState.HUMAN_REVIEW

    state_mapping = {
        "HOT": LeadState.HOT,
        "WARM": LeadState.WARM,
        "COLD": LeadState.COLD,
    }

    if score.category not in state_mapping:
        raise ValueError(
            f"Unknown lead score category: {score.category}"
        )

    return state_mapping[score.category]


def process_state(score: LeadScore) -> LeadState:
    current = LeadState.NEW

    current = transition(current, LeadState.QUALIFIED)

    next_state = determine_next_state(score)

    return transition(current, next_state)
