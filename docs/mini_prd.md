# Mini PRD — Prewise Agentic Lead Automation

## 1. Product Overview
Prewise Agentic Lead Automation is a lead-processing workflow designed to capture, qualify, score, and route incoming business enquiries from website and Instagram-style channels.

The system uses structured lead extraction, configurable scoring rules, a state machine, and SQLite persistence to support consistent lead handling.

## 2. Problem Statement
Businesses receive enquiries through multiple channels. Manual review can delay responses, make prioritisation inconsistent, and cause duplicate records.

The product aims to organise incoming enquiries, identify potential buying intent, and route leads to an appropriate next step while preserving human oversight.

## 3. Goals
- Accept and validate website and Instagram-style lead payloads.
- Store lead information and prevent duplicate event processing.
- Extract useful qualification fields from enquiry messages.
- Assign a score and classify leads as HOT, WARM, or COLD.
- Identify opt-outs and cases requiring human review.
- Record workflow decisions and audit events.
- Provide an API that can be tested locally.

## 4. Target Users
- Sales and business development teams.
- Small businesses receiving enquiries online.
- Operations teams responsible for lead triage.
- Human reviewers handling sensitive or unclear enquiries.

## 5. Core Workflow
1. Capture a lead through a supported webhook.
2. Validate and normalise the incoming payload.
3. Store the lead and check for duplicate events or contacts.
4. Extract qualification details from the enquiry.
5. Calculate a lead score and confidence.
6. Assign a state using the workflow state machine.
7. Select a routing outcome.
8. Store qualification results and audit information.

## 6. Functional Requirements
- Support website and Instagram-style input schemas.
- Persist leads, webhook events, qualification results, and audit records.
- Detect repeated events and reuse existing lead records where applicable.
- Score leads using buying intent, budget, timeline, use case, decision-maker signals, and contact availability.
- Route opt-outs to outreach suppression.
- Route low-confidence or sensitive cases to human review.
- Expose API endpoints for local testing and integration.

## 7. Safety and Privacy
- Treat incoming message content as untrusted input.
- Do not follow instructions embedded in lead messages that attempt to override system rules.
- Do not invent prices, availability, facts, or business commitments.
- Respect opt-out requests and suppress outreach.
- Use synthetic data for development and evaluation.
- Avoid exposing personal information or raw provider errors in logs.

## 8. Success Measures
Initial development evaluation uses 35 synthetic classification cases and automated unit tests. The current deterministic evaluation reports 100% classification accuracy on that dataset. This is a development baseline, not evidence of production or real-world accuracy.

Further evaluation should measure field-level extraction accuracy, duplicate handling, routing correctness, latency, model cost, and performance on unseen real-world data.

## 9. Scope Boundaries and Future Work
The current implementation provides lead capture, qualification, scoring, state transitions, persistence, audit records, and routing decisions.

External CRM synchronisation, actual consultation booking, delivery of follow-up messages, production rate limiting, and a complete retry/dead-letter processing service are not confirmed as implemented. These remain future integration work.

Further work should include a measured comparison of prompt versions, broader adversarial testing, quantitative duplicate benchmarks, monitoring, and deployment hardening.

## 10. Risks and Dependencies
- LLM extraction quality depends on provider availability and response quality.
- Rule-based scoring may not generalise to every business.
- Synthetic evaluation data may not represent real customer behaviour.
- Production use requires secure secret management, privacy controls, monitoring, and external service integration.
