# Lead Automation Workflow

```mermaid
flowchart TD
    A[Website Lead] --> C[Input Validation]
    B[Instagram Lead] --> C
    C --> D[Normalize Lead]
    D --> E[SQLite Storage]
    E --> F{Duplicate Event?}
    F -->|Yes| G[Return Existing Result]
    F -->|No| H[Qualification]
    H --> I[Extract Lead Fields]
    I --> J[Calculate Lead Score]
    J --> K[State Machine]
    K --> L{Final State}
    L -->|HOT| M[Consultation Route]
    L -->|WARM| N[Follow-up Queue]
    L -->|COLD| O[Nurture Queue]
    L -->|OPTED_OUT| P[Suppress Outreach]
    L -->|HUMAN_REVIEW| Q[Manual Review]
    M --> R[Save Result and Audit Log]
    N --> R
    O --> R
    P --> R
    Q --> R
```

## Workflow Notes

- Website and Instagram-style inputs are validated before processing.
- Lead records and webhook events are stored in SQLite.
- Duplicate event identifiers prevent the same event from being processed twice.
- Qualification extracts structured information from the message.
- The scoring component calculates a priority score.
- The state machine determines the final lead state.
- The workflow selects a routing action based on that state.
- Results and workflow activity are recorded for traceability.

## Current Implementation Boundary

The diagram represents the implemented processing flow and routing decisions. Consultation booking, follow-up delivery, nurture messaging, and external CRM synchronization are not confirmed integrations. These are routing destinations or planned downstream actions, not claims of completed external actions.
