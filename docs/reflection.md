# Project Reflection — Prewise Agentic Lead Automation

Building this project helped me understand how an AI-assisted workflow can connect lead capture, qualification, scoring, persistence, and routing into one process.

One important design decision was to separate lead extraction from deterministic scoring and state transitions. This makes the scoring logic easier to test and helps keep routing decisions consistent. I also added duplicate-event handling and audit records so that repeated webhook events can be managed more safely.

During evaluation, an initially missed "ASAP" timeline signal caused a noisy high-intent lead to receive a lower classification. I updated the timeline detection and extraction rules and reran the synthetic evaluation. The final 35-case deterministic evaluation reported 100% classification accuracy, and the automated test suite reported 20 passing tests at the time of that run.

The result should be treated as a development baseline rather than proof of real-world performance. The evaluation uses synthetic data and rule-based extraction; it does not establish Gemini model accuracy. A measured comparison of prompt versions, broader duplicate benchmarks, and production latency and cost measurements remain future work.

The project also helped me recognise the difference between selecting a workflow route and completing an external action. Actual CRM synchronisation, consultation booking, and follow-up delivery require additional integrations. My next steps would be to strengthen error handling and privacy controls, evaluate the prompts against the same held-out dataset, and test the workflow with a wider range of realistic cases.
