
from datetime import datetime, timezone
from uuid import uuid4
from hashlib import sha256

from pydantic import BaseModel, EmailStr
from fastapi import APIRouter

from database import (
    save_lead,
    save_qualification,
    log_audit,
    enqueue_error
)

from agents.workflow import process_lead


router = APIRouter(
    prefix="/webhooks",
    tags=["Lead Capture"]
)


# --------------------------------------------------
# RESPONSE MODEL
# --------------------------------------------------

class NormalizedLead(BaseModel):
    id: str
    source: str
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    company: str | None = None
    message: str
    received_at: datetime

    duplicate: bool = False
    duplicate_event: bool = False

    workflow_status: str = "SKIPPED"
    workflow: dict | None = None
    workflow_error: str | None = None


# --------------------------------------------------
# WEBSITE LEAD INPUT
# --------------------------------------------------

class WebsiteLead(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    company: str | None = None
    message: str
    event_id: str | None = None


# --------------------------------------------------
# INSTAGRAM LEAD INPUT
# --------------------------------------------------

class InstagramLead(BaseModel):
    sender_id: str
    username: str | None = None
    message: str
    phone: str | None = None
    event_id: str | None = None


# --------------------------------------------------
# EVENT ID GENERATION
# --------------------------------------------------

def create_event_id(source, identity, message, supplied_id):

    if supplied_id:
        return supplied_id

    raw = f"{source}|{identity}|{message.strip().lower()}"

    return sha256(
        raw.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# AI WORKFLOW + DATABASE LOGGING
# --------------------------------------------------

def run_lead_workflow(saved_lead):

    result = dict(saved_lead)
    lead_id = result["id"]

    # 1. Skip previously processed webhook events.

    if result.get("duplicate_event"):

        result["workflow_status"] = "SKIPPED"

        log_audit(
            lead_id,
            "DUPLICATE_EVENT_SKIPPED",
            {
                "reason": "Webhook event already processed"
            }
        )

        return result

    # 2. Record workflow start.

    log_audit(
        lead_id,
        "WORKFLOW_STARTED",
        {
            "source": result["source"]
        }
    )

    contact_available = bool(
        result.get("email")
        or result.get("phone")
        or result.get("sender_id")
    )

    try:

        # 3. Run Gemini extraction, scoring and routing.

        workflow_result = process_lead(
            message=result["message"],
            source=result["source"],
            contact_available=contact_available
        )

        # 4. Save AI qualification results.

        save_qualification(
            lead_id,
            workflow_result
        )

        # 5. Record successful completion.

        log_audit(
            lead_id,
            "WORKFLOW_COMPLETED",
            {
                "final_state": workflow_result["final_state"],
                "score": workflow_result["qualification"]["score"],
                "routing_action": workflow_result["routing"]["action"]
            }
        )

        result["workflow"] = workflow_result
        result["workflow_status"] = "SUCCESS"

    except Exception as exc:

        error_message = str(exc)

        # 6. Save processing failure for later review.

        enqueue_error(
            lead_id,
            error_message
        )

        log_audit(
            lead_id,
            "WORKFLOW_FAILED",
            {
                "error": error_message
            }
        )

        result["workflow_status"] = "ERROR"
        result["workflow_error"] = error_message

    return result


# --------------------------------------------------
# WEBSITE WEBHOOK
# --------------------------------------------------

@router.post(
    "/website",
    response_model=NormalizedLead
)
def capture_website_lead(payload: WebsiteLead):

    now = datetime.now(timezone.utc)

    identity = (
        str(payload.email).lower()
        if payload.email
        else (payload.phone or "")
    )

    event_id = create_event_id(
        "website",
        identity,
        payload.message,
        payload.event_id
    )

    lead = {
        "id": str(uuid4()),
        "source": "website",
        "name": payload.name,
        "email": (
            str(payload.email)
            if payload.email
            else None
        ),
        "phone": payload.phone,
        "company": payload.company,
        "sender_id": None,
        "message": payload.message,
        "received_at": now.isoformat(),
        "event_id": event_id
    }

    saved = save_lead(lead)

    return run_lead_workflow(saved)


# --------------------------------------------------
# INSTAGRAM WEBHOOK
# --------------------------------------------------

@router.post(
    "/instagram",
    response_model=NormalizedLead
)
def capture_instagram_lead(payload: InstagramLead):

    now = datetime.now(timezone.utc)

    identity = payload.phone or payload.sender_id

    event_id = create_event_id(
        "instagram",
        identity,
        payload.message,
        payload.event_id
    )

    lead = {
        "id": str(uuid4()),
        "source": "instagram",
        "name": payload.username,
        "email": None,
        "phone": payload.phone,
        "company": None,
        "sender_id": payload.sender_id,
        "message": payload.message,
        "received_at": now.isoformat(),
        "event_id": event_id
    }

    saved = save_lead(lead)

    return run_lead_workflow(saved)
