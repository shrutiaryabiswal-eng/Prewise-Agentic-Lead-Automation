
# Lead Automation Evaluation Report

## 1. Objective

Evaluate the lead classification and routing logic using a synthetic dataset covering buying intent, urgency, opt-outs, human-review cases, incomplete information, noisy messages, and adversarial input.

The evaluation has two parts:

1. Rule-based baseline evaluation using simulated extraction.
2. Gemini Prompt v1.0 versus Prompt v2.0 comparison using actual Gemini API calls.

The objective is to assess classification behavior, prompt effectiveness, reliability, and areas requiring further validation.

## 2. Dataset

The evaluation contains 35 synthetic lead examples.

| Expected category | Number of cases |
|---|---:|
| HOT | 9 |
| WARM | 9 |
| COLD | 9 |
| OPTED_OUT | 3 |
| HUMAN_REVIEW | 5 |
| **Total** | **35** |

The dataset includes:

- High- and medium-intent buying signals
- Different budget and timeline scenarios
- Incomplete lead information
- Noisy and ambiguous messages
- Opt-out requests
- Sensitive scenarios
- Adversarial input

All examples are synthetic and do not represent actual customer data.

## 3. Rule-Based Baseline Classification Results

The initial evaluation used a deterministic, rule-based simulated extraction function followed by the project's scoring and state-transition logic.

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

### 3.1 Confusion Matrix

Rows represent actual labels; columns represent predicted labels.

| Actual / Predicted | HOT | WARM | COLD | OPTED_OUT | HUMAN_REVIEW |
|---|---:|---:|---:|---:|---:|
| HOT | 9 | 0 | 0 | 0 | 0 |
| WARM | 0 | 9 | 0 | 0 | 0 |
| COLD | 0 | 0 | 9 | 0 | 0 |
| OPTED_OUT | 0 | 0 | 0 | 3 | 0 |
| HUMAN_REVIEW | 0 | 0 | 0 | 0 | 5 |

### 3.2 Evaluation Methodology

The baseline evaluation runner uses a deterministic, rule-based simulated extraction function followed by the project's scoring and state-transition logic.

It does not call Gemini for these 35 evaluation cases.

Consequently, these metrics measure the behavior of the rule-based baseline on this particular synthetic dataset. They do not establish Gemini model accuracy, production performance, or generalization to unseen real-world leads.

## 4. Gemini Prompt A/B Evaluation

A separate experiment compared two qualification prompt versions using actual Gemini API calls.

### 4.1 Experiment Configuration

| Parameter | Configuration |
|---|---|
| Model | gemini-3.5-flash-lite |
| Dataset | 35 synthetic lead examples |
| Prompt versions | v1.0 and v2.0 |
| Temperature | 0.1 |
| Response format | Structured JSON |
| Schema validation | LeadExtraction Pydantic model |
| Scoring logic | Shared scoring function |
| State transitions | Shared state machine |
| Successful requests | 35 per prompt |
| Failed requests | 0 per prompt |

Both prompt versions were evaluated against the same 35 synthetic examples.

### 4.2 Results

| Metric | Prompt v1.0 | Prompt v2.0 |
|---|---:|---:|
| Accuracy | 80.00% | 91.43% |
| HOT recall | 88.89% | 88.89% |
| Successful cases | 35 | 35 |
| Failed cases | 0 | 0 |
| Average latency | 1515.85 ms | 1534.42 ms |

### 4.3 Analysis

Prompt v2.0 achieved 91.43% accuracy compared with 80.00% for Prompt v1.0, an improvement of 11.43 percentage points.

Both prompts achieved the same HOT recall of 88.89%.

Prompt v2.0 correctly classified all five HUMAN_REVIEW examples. Prompt v1.0 incorrectly classified three of these examples as COLD.

Average latency increased slightly from 1515.85 ms with v1.0 to 1534.42 ms with v2.0.

The results indicate that v2.0 handled uncertain and human-review scenarios more effectively on this dataset.

### 4.4 Prompt Selection

Prompt v2.0 is selected as the preferred qualification prompt for the current prototype.

The selection is based on:

- Higher overall classification accuracy.
- Better handling of HUMAN_REVIEW examples.
- Unchanged HOT recall.
- Only a small increase in average response latency.

This selection is based on the current synthetic evaluation and should be validated further using independently labelled real-world examples.

### 4.5 Gemini Experiment Limitations

- The dataset contains only 35 synthetic examples.
- Accuracy measures final workflow classification, not field-level extraction accuracy alone.
- Both prompt versions use the same scoring and state-transition logic.
- The dataset was also used during baseline refinement, so this is not an independent holdout evaluation.
- Results do not establish production performance or generalization to real customer messages.
- Latency measurements are based on successful API calls and do not represent production end-to-end latency.

## 5. Failure Analysis and Iteration

During an earlier baseline evaluation, a noisy HOT lead containing the term "ASAP" was classified as WARM because the simulated extraction baseline did not recognize that urgency phrase.

The timeline detection and extraction rules were updated to recognize "ASAP".

The evaluation was rerun, and the case was then classified as HOT.

This demonstrates an iterative improvement to the rule-based baseline.

Because the same synthetic examples were used during refinement, the final baseline result is not an independent holdout evaluation.

The Gemini prompt comparison also identified classification errors:

- Both prompt versions classified one HOT example as WARM.
- Both prompt versions classified one WARM example as COLD.
- Both prompt versions classified one COLD example as OPTED_OUT.
- Prompt v1.0 incorrectly classified three HUMAN_REVIEW examples as COLD.
- Prompt v2.0 correctly classified all five HUMAN_REVIEW examples.

These errors indicate opportunities to improve intent interpretation, urgency extraction, and the handling of ambiguous or sensitive messages.

## 6. Automated Test Coverage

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

These tests validate implemented application behavior. They do not replace integration testing with actual external services.

## 7. Reliability and Operational Considerations

The prototype includes structured extraction, scoring, state transitions, webhook event handling, and audit/error recording.

Further operational improvements are required before production deployment:

- Add rate limiting and request throttling.
- Implement reliable retry and replay handling for failed webhook workflows.
- Add stronger monitoring and error reporting.
- Evaluate schema validation and malformed model responses.
- Measure end-to-end latency and model token costs.
- Validate external integrations and routing actions.
- Add stronger protection against prompt injection and untrusted input.

The current routing actions represent internal workflow decisions. They do not independently confirm real bookings or send actual external follow-up messages.

## 8. Metrics Not Yet Measured

The following areas require further evaluation:

- Field-level extraction accuracy against independently annotated labels
- Production routing correctness
- End-to-end latency distribution, including percentile measurements
- Token usage and model cost
- Real-world conversion performance
- Quantitative duplicate-detection benchmark
- Performance on a larger, independently labelled dataset

A Gemini Prompt v1.0 versus v2.0 comparison has been completed on the 35 synthetic examples. However, independent validation on real-world data is still required.

Duplicate handling is covered by unit tests, but a separate quantitative duplicate-detection benchmark has not yet been reported.

## 9. Conclusion

The rule-based baseline achieved 100% accuracy on the 35 synthetic evaluation cases, and the automated test suite passed all 20 tests.

A separate Gemini prompt comparison achieved 80.00% accuracy with Prompt v1.0 and 91.43% with Prompt v2.0.

Prompt v2.0 was selected as the preferred qualification prompt for the current prototype because it achieved higher overall accuracy and better handling of human-review scenarios without reducing HOT recall.

These results provide initial evidence of the scoring, state-transition, and LLM-based qualification behavior.

However, the synthetic dataset is small and was used during development and refinement. The reported results do not establish production readiness or real-world accuracy.

Further validation using independently labelled leads, production-like testing, cost measurements, reliability improvements, and verified external integrations is required before deployment.
