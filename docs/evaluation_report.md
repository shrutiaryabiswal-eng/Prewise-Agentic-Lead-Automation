# Lead Automation Evaluation Report

## 1. Objective

Evaluate the lead classification and routing logic using a synthetic dataset covering buying intent, lead urgency, opt-outs, human-review cases, and noisy messages.

## 2. Dataset

- Total synthetic cases: 35
- HOT: 9
- WARM: 9
- COLD: 9
- OPTED_OUT: 3
- HUMAN_REVIEW: 5

The dataset also includes noisy messages, incomplete information, sensitive scenarios, and adversarial input.

## 3. Classification Results

| Metric | Result |
|---|---:|
| Total cases | 35 |
| Correct predictions | 35 |
| Incorrect predictions | 0 |
| Overall accuracy | 100.00% |
| HOT precision | 100.00% |
| HOT recall | 100.00% |
| WARM precision | 100.00% |
| WARM recall | 100.00% |
| COLD precision | 100.00% |
| COLD recall | 100.00% |
| OPTED_OUT precision | 100.00% |
| OPTED_OUT recall | 100.00% |
| HUMAN_REVIEW precision | 100.00% |
| HUMAN_REVIEW recall | 100.00% |

## 4. Confusion Matrix

Rows represent actual labels; columns represent predicted labels.

| Actual / Predicted | HOT | WARM | COLD | OPTED_OUT | HUMAN_REVIEW |
|---|---:|---:|---:|---:|---:|
| HOT | 9 | 0 | 0 | 0 | 0 |
| WARM | 0 | 9 | 0 | 0 | 0 |
| COLD | 0 | 0 | 9 | 0 | 0 |
| OPTED_OUT | 0 | 0 | 0 | 3 | 0 |
| HUMAN_REVIEW | 0 | 0 | 0 | 0 | 5 |

## 5. Evaluation Method

The evaluation runner uses a deterministic, rule-based simulated extraction function and the project's scoring and state-transition logic.

It does not call Gemini for these 35 evaluation cases. Therefore, these metrics measure performance on this synthetic test set only. They do not establish real-world accuracy or Gemini model performance.

## 6. Failure Analysis and Improvement

An initial noisy HOT lead containing the term "ASAP" was classified as WARM because the simulated extraction baseline did not recognize that urgency phrase.

The timeline detection and extraction rules were updated to recognize "ASAP". The evaluation was rerun, and the case was then classified as HOT.

This demonstrates a targeted improvement to the rule-based baseline. The final result should not be interpreted as independent validation on unseen real-world data.

## 7. Additional Evaluation Coverage

The automated test suite currently includes tests for:

- Duplicate webhook event idempotency
- Cross-source email deduplication
- Cross-source phone deduplication
- Phone normalization
- Audit log storage
- HOT, WARM, and COLD scoring
- Opt-out handling
- Sensitive lead human review
- Low-confidence human review
- Valid and invalid state transitions

Latest test run: 20 passed.

## 8. Metrics Not Yet Measured

The current evaluation does not provide measured results for:

- Field-level extraction accuracy against independently annotated labels
- Actual Gemini prompt v1.0 versus v2.0 comparison
- Production routing correctness
- End-to-end latency distribution
- Token usage or model cost
- Real-world conversion performance

Duplicate handling is covered by unit tests, but a separate quantitative duplicate-detection benchmark has not yet been reported.

## 9. Conclusion

The current implementation passes its 35 synthetic classification cases and 20 automated unit tests. The evaluation provides an initial validation of the rule-based scoring and state-transition logic.

Further work is required to compare actual LLM prompt versions, evaluate on independently labelled data, measure latency and cost, and validate external integrations before production deployment.
