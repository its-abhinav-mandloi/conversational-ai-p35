# Evidence — P35: Agricultural Knowledge Navigator

This folder holds output from real runs of the code. The files the team edits by hand are listed at the end.

## Output from runs
- `evidence/transcripts/scenarios_<UTC-TIMESTAMP>.json` and `latest_scenarios.json`: full HTTP responses, citations, warnings and `TurnTrace` records from `python scripts/run_scenarios.py`, run against the FastAPI app in `AGRI_LLM_MODE=local-only` with `sentence-transformers/all-MiniLM-L6-v2` and ChromaDB.
- `evidence/transcripts/scenarios_<UTC-TIMESTAMP>.md` and `latest_scenarios.md`: readable transcripts of the 5 scenarios (`SC-01` to `SC-05`) and the 2 negative/edge scenarios (`NEG-01`, `NEG-02`); the 10 Dec runs (`scenarios_20261210T182246Z` on macOS after PRs #1–#6, and `scenarios_20261210T192157Z` on the Prayogshala GPU lab, which is now `latest_scenarios.*`) also record the limitation probes `LIM-01`–`LIM-04`.
- `evidence/transcripts/live_api_session_20261209.txt`: terminal output of a live `uvicorn` + `curl` session (health, session creation, two-turn clarification) on 9 Dec 2026; matching screenshots are `report/figures/screenshot_swagger_ui.png` and `report/figures/screenshot_session_traces.png`.
- `evidence/guardrail_probes/guardrail_probe_<label>_<UTC-TIMESTAMP>.{md,json}`: runs of `python scripts/probe_guardrails.py` (12 guardrail inputs, fresh session each) before (`39f6392`, 4/12) and after (`1549d2e`, 12/12) the guardrail fix in `domain_data.py`, plus runs on the final rules (`c34dcb1`, label `final`), with MiniLM on macOS (`60799c5`, label `macos-minilm`) and on the final merged code (`50a9886`, label `final-main`), all 12/12; summarised in report Section 7.4.
- `docs/reviews/pritish_review_retrieval_grounded_answer.md`: Pritish's cross-module review of `retrieval.py` and `grounded_answer.py`.
- `evidence/test-results/pytest_results_integrated_20261210.txt`: final `pytest -v` run (82 passed) and `ruff check` on macOS with MiniLM after PRs #1–#6 (commit `53860d0`). Earlier runs: `pytest_results.txt` (75 passed after PRs #1–#4, commit `3385202`), `pytest_results_pritish_macos.txt` (61, `60799c5`), `ravi_api_config_pytest.txt` (34, `a85d672`).
- `docs/reviews/abhinav_review_repository_state.md`: Abhinav's cross-module review of `repository.py`.
- `evidence/prayogshala/`: run of the tagged code (`2ac68b8`) on the BITS Prayogshala GPU lab (NVIDIA A40) on 10 Dec 2026: `pytest -v` (82 passed), `run_scenarios.py` (`evidence/transcripts/scenarios_20261210T192157Z.*`, now also `latest_scenarios.*`), `probe_guardrails.py --label prayogshala` (12/12) and a live API session, plus the notebook with all outputs; see `evidence/prayogshala/README.md` and report Section 7.5. Screenshots: `report/figures/prayogshala_*`.

## Files the team edits
- `report/Group_92_A1_PhaseI_Report.md` — the Phase I report; the remaining `TODO` items (video timestamps, Stream link) are listed in `SUBMISSION_CHECKLIST.md`.
- `report/REPORT_TEMPLATE.md` — the original 10-section report template (kept for reference).
- `CONTRIBUTIONS.md` — who owns what, commit IDs and the signed contribution declarations.
- `STREAM_LINK.txt` — the Microsoft Stream link (still a placeholder until the video is uploaded).
