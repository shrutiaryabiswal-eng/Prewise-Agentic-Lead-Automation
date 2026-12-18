# Lead Automation Evaluation Report

## 1. Objective

Evaluate the lead classification and routing logic using a synthetic dataset covering buying intent, urgency, opt-outs, human-review cases, incomplete information, noisy messages, and adversarial input.

## 2. Dataset

The evaluation contains 35 synthetic cases:

| Expected category | Number of cases |
|---|---:|
| HOT | 9 |
| WARM | 9 |
| COLD | 9 |
| OPTED_OUT | 3 |
| HUMAN_REVIEW | 5 |
| **Total** | **35** |

The dataset includes noisy messages, incomplete information, sensitive scenarios, and adversarial input.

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

## 5. Evaluation Methodology

The evaluation runner uses a deterministic, rule-based simulated extraction function followed by the project's scoring and state-transition logic.

It does not call Gemini for these 35 evaluation cases.

Consequently, these metrics measure the behavior of the rule-based baseline on this particular synthetic dataset. They do not establish Gemini model accuracy, production performance, or generalization to unseen real-world leads.

## 6. Failure Analysis and Iteration

During an earlier evaluation, a noisy HOT lead containing the term "ASAP" was classified as WARM because the simulated extraction baseline did not recognize that urgency phrase.

The timeline detection and extraction rules were updated to recognize "ASAP". The evaluation was rerun, and the case was then classified as HOT.

This demonstrates an iterative improvement to the rule-based baseline. Because the same synthetic examples were used during refinement, the final result is not an independent holdout evaluation.

## 7. Automated Test Coverage

The automated test suite includes tests for:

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

Latest recorded test run: **20 passed**.

## 8. Metrics Not Yet Measured

The following areas require further evaluation:

- Field-level extraction accuracy against independently annotated labels
- Actual Gemini Prompt v1.0 versus Prompt v2.0 comparison
- Production routing correctness
- End-to-end latency distribution
- Token usage and model cost
- Real-world conversion performance
- Quantitative duplicate-detection benchmark

Duplicate handling is covered by unit tests, but a separate quantitative duplicate-detection benchmark has not yet been reported.

## 9. Conclusion

The implementation passes its 35 synthetic classification cases and 20 automated tests.

The results provide an initial validation of the rule-based scoring and state-transition logic. Further work is required to compare actual LLM prompt versions, evaluate on independently labelled data, measure latency and cost, and validate external integrations before production deployment.