# Lead Scoring Rubric

## Purpose
Prioritize incoming business leads using observable buying signals. The score supports routing decisions and does not replace human judgment.

## Scoring Criteria

| Signal | Points | Evidence |
|---|---:|---|
| High buying intent | +20 | Explicit request to purchase, start, or book |
| Medium buying intent | +10 | Exploring a relevant service |
| Budget provided | +15 | Explicit budget or amount |
| Immediate / urgent timeline | +25 | ASAP, immediately, urgent, within 7 days |
| Near-term timeline | +20 | Within 30 days |
| Longer-term timeline | +10 | Within 90 days |
| Clear use case | +15 | Specific business problem or application |
| Decision-maker signal | +10 | Explicit founder, owner, or decision-maker role |
| Contact available | +15 | Usable contact information |

Maximum score: 100.

The implementation caps the score at 100. Only signals supported by extracted information should contribute points.

## Classification Thresholds

| Score / Condition | Classification | Routing |
|---|---|---|
| 70–100 | HOT | Consultation route |
| 35–69 | WARM | Follow-up queue |
| 0–34 | COLD | Nurture queue |
| Explicit opt-out | OPTED_OUT | Suppress outreach |
| Sensitive, uncertain, or human request | HUMAN_REVIEW | Manual assessment |

## Priority and Safety Rules

1. Opt-out takes priority and suppresses outreach.
2. Cases requiring human review must not enter automated outreach.
3. Missing or contradictory information should not be invented.
4. A high score does not override an opt-out or human-review requirement.
5. Prices, availability, and commitments must never be fabricated.
6. Scores are prioritization signals, not guarantees of conversion.

## Confidence

Confidence is extracted as a value between 0 and 1.

The current implementation sends leads with confidence below 0.65 to human review. Sensitive cases and recognized human requests also require review.

## Limitations

This is a heuristic scoring rubric. The weights and thresholds are initial design choices and have not been calibrated against real customer conversion data. They should be reviewed using representative, consented data before production use.
