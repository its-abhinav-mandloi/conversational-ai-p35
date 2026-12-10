# Verification Evidence — P35: Agricultural Knowledge Navigator

This directory separates **generated runtime evidence** from **editable team templates**.

## Generated Evidence (Observed in Workspace)
- `evidence/transcripts/scenarios_<UTC-TIMESTAMP>.json` & `evidence/transcripts/latest_scenarios.json`: Full HTTP responses, citations, warnings, and structured `TurnTrace` records produced by `python scripts/run_scenarios.py` against the FastAPI application in `AGRI_LLM_MODE=local-only` using `sentence-transformers/all-MiniLM-L6-v2` and `ChromaDB`.
- `evidence/transcripts/scenarios_<UTC-TIMESTAMP>.md` & `evidence/transcripts/latest_scenarios.md`: Human-readable formatted transcripts of the 5 functional scenarios (`SC-01` through `SC-05`) and 2 negative/edge scenarios (`NEG-01`, `NEG-02`).
- `evidence/transcripts/live_api_session_20261209.txt`: Terminal output of a live `uvicorn` + `curl` session (health, session creation, two-turn clarification) on 9 Dec 2026; matching screenshots are `report/figures/screenshot_swagger_ui.png` and `report/figures/screenshot_session_traces.png`.
- `evidence/guardrail_probes/guardrail_probe_<label>_<UTC-TIMESTAMP>.{md,json}`: Real runs of `python scripts/probe_guardrails.py` (12 guardrail inputs, fresh session each) before (`39f6392`, 4/12) and after (`1549d2e`, 12/12) the guardrail fix in `domain_data.py`, plus a run on the final rules (`c34dcb1`, label `final`, 12/12); summarised in report Section 7.4.
- `docs/reviews/pritish_review_retrieval_grounded_answer.md`: Pritish's cross-module review of `retrieval.py` and `grounded_answer.py`.
- `evidence/test-results/pytest_results.txt`: Actual terminal output from running `pytest -v` across all 20 deterministic unit and integration tests.

## Separate Templates (Require Team Completion Before Final Submission)
- `report/Group_92_A1_PhaseI_Report.md` — Filled Phase I report; remaining `[TEAM-TO-FILL]` slots are listed in `SUBMISSION_CHECKLIST.md`.
- `report/REPORT_TEMPLATE.md` — Structured 10-section technical report template with `[TEAM-TO-FILL]` slots for screenshots, individual commit IDs, and Microsoft Stream timestamps.
- `CONTRIBUTIONS.md` — Editable four-member ownership matrix template.
- `STREAM_LINK.txt` — Placeholder for the institutional Microsoft Stream demonstration URL.
