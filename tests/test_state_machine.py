import pytest

from agents.scorer import LeadScore
from agents.state_machine import (
    LeadState,
    determine_next_state,
    process_state,
    transition,
)


def make_score(category="HOT", opt_out=False, review=False):
    return LeadScore(
        score=80,
        category=category,
        reasons=["Test reason"],
        confidence=0.95,
        requires_human_review=review,
        opt_out=opt_out,
    )


def test_hot_state():
    assert process_state(make_score("HOT")) == LeadState.HOT


def test_warm_state():
    assert process_state(make_score("WARM")) == LeadState.WARM


def test_cold_state():
    assert process_state(make_score("COLD")) == LeadState.COLD


def test_opt_out_state():
    assert process_state(
        make_score(opt_out=True)
    ) == LeadState.OPTED_OUT


def test_human_review_state():
    assert process_state(
        make_score(review=True)
    ) == LeadState.HUMAN_REVIEW


def test_invalid_transition():
    with pytest.raises(ValueError):
        transition(LeadState.NEW, LeadState.HOT)


def test_unknown_category():
    with pytest.raises(ValueError):
        determine_next_state(make_score("UNKNOWN"))
