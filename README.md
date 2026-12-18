# Prewise Agentic Lead Automation

An AI-assisted lead automation system that captures leads from multiple sources, extracts qualification details, scores leads, stores records, and selects the next action.

## 1. Project Overview

The workflow follows five stages:

1. **Capture** – Accept website and Instagram-style lead payloads.
2. **Qualify** – Extract service requirements, budget, timeline, use case, intent, and other signals.
3. **Store** – Save leads and event records in SQLite with duplicate detection.
4. **Score** – Classify leads as HOT, WARM, COLD, OPTED_OUT, or HUMAN_REVIEW.
5. **Act** – Select a routing decision based on the lead's final state.

## 2. Architecture

```text
Website Webhook ─┐
                 ├──> Input Validation
Instagram Webhook┘
                        |
                        v
                 Lead Normalization
                        |
                        v
                 SQLite Lead Storage
                 (Deduplication)
                        |
                        v
                 Lead Qualification
                        |
                        v
                   Lead Scoring
                        |
                        v
                  State Machine
                        |
                        v
                  Route Selection
                        |
          ┌─────────────┼──────────────┐
          v             v              v
        HOT           WARM/COLD    HUMAN REVIEW
   Consultation      Follow-up      Manual review
      route            route
          |
          v
       Audit Logs
```

The current routing layer selects and returns actions. It does not independently book consultations or send follow-up messages.

## 3. Technology Stack

- Python
- FastAPI
- Pydantic
- SQLite
- Google Gemini API integration
- Pytest

## 4. Project Structure

Prewise-Agentic-Lead-Automation/
├── agents/
│   ├── qualifier.py
│   ├── scorer.py
│   ├── state_machine.py
│   └── workflow.py
├── api/
│   └── webhooks.py
├── docs/
│   ├── evaluation_report.md
│   ├── mini_prd.md
│   ├── reflection.md
│   ├── scoring_rubric.md
│   └── workflow_diagram.md
├── evaluation/
│   ├── dataset.py
│   ├── run_evaluation.py
│   ├── compare_prompts.py
│   └── prompt_comparison_results.json
├── prompts/
│   └── qualification_prompts.md
├── tests/
│   ├── test_database.py
│   └── test_score.py
│   ├── test_state_machine.py
├── database.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore


## 5. Setup and Installation

Clone the repository:

```bash
git clone https://github.com/shrutiaryabiswal-eng/Prewise-Agentic-Lead-Automation.git
cd Prewise-Agentic-Lead-Automation
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

The Gemini prompt comparison experiment was run using
`gemini-3.5-flash-lite`.

The application reads the model name from the `GEMINI_MODEL`
environment variable. If this variable is not configured,
the qualification module uses `gemini-2.5-flash` as its
fallback default.

Keep your `.env` file private. Never commit API keys or
real customer information.


Keep `.env` private. Never commit API keys or real customer information.

## 6. Run the Application

Start the FastAPI server:

```bash
python -m uvicorn main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

Webhook endpoints:

- `POST /webhooks/website`
- `POST /webhooks/instagram`

Use synthetic data when testing.

## 7. Lead Scoring

The scoring component considers signals such as:

- Buying intent
- Budget availability
- Project timeline
- Use case
- Decision-maker signals
- Contact availability

The workflow assigns one of these outcomes:

| Category | Meaning |
|---|---|
| HOT | Strong buying signals and high priority |
| WARM | Potential lead requiring follow-up |
| COLD | Low or early-stage buying intent |
| OPTED_OUT | Must be excluded from outreach |
| HUMAN_REVIEW | Requires human assessment |

Sensitive requests, unclear information, and human-review requests should not be treated as ordinary automated sales opportunities.

## 8. Duplicate Handling and Auditability

The SQLite storage layer includes:

- Lead records
- Webhook event records
- Qualification results
- Audit logs
- Error queue

Event identifiers support idempotency. Email and normalized phone matching support cross-source duplicate detection.

## 9. Tests

Run the test suite:

```bash
python -m pytest -v
```


### Rule-Based Baseline Evaluation

Run the deterministic evaluation:

```bash
python -m evaluation.run_evaluation
```

The synthetic evaluation dataset contains 35 lead examples.

| Metric | Result |
|---|---:|
| Synthetic leads | 35 |
| Correct predictions | 35/35 |
| Overall accuracy | 100% |
| HOT lead recall | 100% |

This evaluation uses deterministic, rule-based simulated
extraction. It is a baseline result and does not represent
Gemini model accuracy or real-world production performance.

### Gemini Prompt Comparison

Run the Gemini prompt comparison:

```bash
python -m evaluation.compare_prompts
```

The experiment compares two qualification prompt versions
using the same 35 synthetic examples and the same downstream
scoring and state-machine workflow.

Model: `gemini-3.5-flash-lite`

| Metric | Prompt v1.0 | Prompt v2.0 |
|---|---:|---:|
| Accuracy | 80.00% | 91.43% |
| HOT recall | 88.89% | 88.89% |
| Successful requests | 35/35 | 35/35 |
| Failed requests | 0 | 0 |
| Average latency per successful request | 1515.85 ms | 1534.42 ms |

Prompt v2.0 improved overall classification accuracy by
11.43 percentage points. It also correctly classified all
five HUMAN_REVIEW examples in this experiment.

Prompt v2.0 was selected as the preferred prompt for this
prototype based on these results.

The dataset is small and synthetic, not an independent
holdout dataset. These results should not be interpreted as
production accuracy or a guarantee of real-world performance.

Detailed results are available in:

- `evaluation/prompt_comparison_results.json`
- `docs/evaluation_report.md`
- `prompts/qualification_prompts.md`

## 10. Current Scope and Limitations

- Gemini-based qualification is integrated in the qualification module and requires a valid API key to run.
- The synthetic evaluation uses a separate rule-based baseline.
- Routing decisions are generated by the workflow; external CRM updates, consultation booking, and message delivery are not confirmed integrations.
- Evaluation results are based on a small synthetic dataset and should not be interpreted as production performance.
- Production deployment would require additional monitoring, security testing, rate limiting, and integration testing.
- The Gemini prompt comparison used `gemini-3.5-flash-lite`.
  The application reads the model from `GEMINI_MODEL`; its
  fallback default is `gemini-2.5-flash`.

## 11. Responsible Automation

- Use synthetic data for development and evaluation.
- Protect API keys and personal information.
- Respect opt-out requests.
- Route sensitive or uncertain cases to human review.
- Do not invent prices, availability, or business commitments.
- Treat incoming lead messages as untrusted input.

## 12. Repository

GitHub: https://github.com/shrutiaryabiswal-eng/Prewise-Agentic-Lead-Automation
