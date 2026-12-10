# AI-Tool Use Disclosure — Group 92 (P35: Agricultural Knowledge Navigator)

## 1. Disclosure Statement
AI coding assistance (Google Antigravity agent; Gemini model) was used during Phase I development as an engineering productivity aid. In accordance with course academic-integrity rules, all four team members must personally **review, understand, adapt, execute, test, and defend** every component, design choice, and claim in this repository before final submission and during the Microsoft Stream demonstration.

## 2. Scope of AI Assistance Used
| Area | Purpose of AI Assistance | What the Team Must Verify & Own |
|---|---|---|
| Project scaffolding & FastAPI routes | Drafted `src/agri_navigator/api.py`, `config.py`, and `schemas.py` structure | Verify route contracts, error status codes, and environment variable handling |
| Core orchestrator & persistence | Drafted `orchestrator.py` goal/action loop and `repository.py` SQLite queries | Review decision transitions, state read/write points, and SQL parameterization |
| L6 & L7–L8 modules | Drafted `retrieval.py` Chroma ingestion/search and `grounded_answer.py` citation checks | Validate chunking determinism, similarity threshold (`0.32`), and refusal rules |
| Synthetic corpus & tests | Drafted initial 6 synthetic crop-care markdown guides and `tests/*.py` | Audit agricultural accuracy, licensing notes, and test coverage |
| Documentation templates | Drafted `docs/*.md`, `README.md`, and `report/REPORT_TEMPLATE.md` | Fill team-specific fields, add real screenshots/commits, and verify claims |

## 3. Team Verification Checklist (To Be Completed by Members)
- [ ] Every team member has read and executed their assigned module locally.
- [ ] Every team member has made real, verified Git commits reflecting their adaptations/tests.
- [ ] Every screenshot, commit ID, and video timestamp in the final PDF report was directly observed by the team.

## 4. Representative Prompt
The whole Phase I implementation was generated from one structured agent prompt, committed in full as [`ANTIGRAVITY_IMPLEMENTATION_PROMPT.md`](../ANTIGRAVITY_IMPLEMENTATION_PROMPT.md). The team filled its configuration block with `PROJECT_NUMBER: P35`, `GROUP_ID: Group_92`, `REPOSITORY_NAME: conversational-ai-p35` and the four BITS IDs. In summary it instructed the agent to:

1. Read the assignment brief, implement the exact Appendix-A row (P35) with L1–L3 plus exactly two L4–L8 capabilities (L6 and L7–L8), and add no Phase II features.
2. Follow integrity rules: no invented names, commits, screenshots, video times or test results; no secrets; synthetic data only.
3. Build a FastAPI app with typed schemas, SQLite state, Chroma retrieval, grounded answers with verified citations and refusals, a scenario runner, a pytest suite, docs and a report template, and pass tests and lint before pushing.

**Commits produced by the AI assistant:** `5a4e6bd`, `b9781ee`, `203b368`, `6d4435a`, `e298019` (committed by Abhinav Mandloi).

**Manual verification and changes by the team:**

- **Ravi (`2025aa05029`):** Reviewed `src/agri_navigator/config.py`, `src/agri_navigator/api.py`, `src/agri_navigator/schemas.py`, `tests/test_config.py`, and `tests/test_api.py`; fixed ignored Python settings overrides (`populate_by_name=True`) and moved storage/embedder initialization to the FastAPI `lifespan` startup hook (`a85d672`, 34 tests in `evidence/test-results/ravi_api_config_pytest.txt`). After integration on `e0d3862`, personally re-ran `.venv/bin/pytest -v` (82 passed in 24.08s, including all 17 API and config tests and the HTTP 409 conflict-retry test) and `.venv/bin/ruff check src tests scripts` (all checks passed) locally on macOS with Python 3.11.7 and the cached `all-MiniLM-L6-v2` model.

- **Abhinav (`2025aa05473`):** Fixed sentence selection and the citation list in `grounded_answer.py` (`c8db46b`, `1732142`), tightened `validate_citations` (`7531c55`), mapped exhausted session retries to HTTP 409 and kept the pending crop question (`326dfe0`), reviewed `repository.py` (`docs/reviews/abhinav_review_repository_state.md`). Drafted with Claude; re-ran on macOS with MiniLM: 82 passed (`50a9886`).
- **Pritish (`2025aa05686`):** Reviewed and can explain the guardrail rules in `domain_data.py` and the decision loop in `orchestrator.py`, including the pending-question change merged from `326dfe0`. Changes: probe script `39f6392`; rule fixes and 33 tests `1549d2e`, `c34dcb1`; cross-module review `a475c09`; `tests/conftest.py` fix `f292f38`. Ran on my Mac with MiniLM: the full suite (61 passed at `60799c5`; 75 passed at `3385202` after the conftest fix) and the guardrail probe (12/12). The before/after probe runs (4/12 → 12/12) and the regression comparison against the original rules were run by Claude in its sandbox. The run on the BITS Prayogshala GPU lab (report Section 7.5) was in my lab session, with Claude typing the notebook cells through the browser.

- **Siddarth (`2025aa05446`):** Added the stale-turn write guard and the 3-attempt turn retry in `repository.py`/`orchestrator.py`, the bounded-history fix, repository and state-continuity tests, and the `LIM` probes in `run_scenarios.py` (`f4582df`, PR #1). 

## 5. Individual AI-Use Declarations
The brief requires every member to submit an individual AI-use declaration.

| Member | BITS ID | AI tools used personally and for what | Parts generated or adapted | What I changed, tested and verified | Signature / date |
|---|---|---|---|---|---|
| Ravi | `2025aa05029` | OpenAI Codex: repository review, API/configuration fixes, regression tests and documentation drafts | Settings override handling, application startup, test client lifecycle, API/configuration tests and contribution notes | Assisted verification: 34 tests passed (`a85d672`, `evidence/test-results/ravi_api_config_pytest.txt`); Ruff passed. Personal verification: reviewed `config.py`, `api.py`, `schemas.py`, `test_config.py`, and `test_api.py` (`populate_by_name=True` override precedence, `lifespan` startup wiring, 400/404/409/422 error mapping); locally executed `.venv/bin/pytest -v` (82 passed in 24.08s on integrated `e0d3862`, Python 3.11.7, cached `all-MiniLM-L6-v2`) and `.venv/bin/ruff check src tests scripts` (all checks passed). | Ravi Kumar V, `11-12-2026` |
| Pritish | `2025aa05686` | Claude (Anthropic): review of my module for bugs; drafting the rule changes, tests, probe script and review note; running the probes and tests | `39f6392`: probe script + failing 'before' run; `1549d2e`: `domain_data.py` rules + 28 tests + 'after' run; `c34dcb1`: regression fix after comparing with the original rules + 5 tests + final run; `a475c09`: review of `retrieval.py`/`grounded_answer.py`; `f292f38`: `tests/conftest.py` fix for the macOS open-file limit; `3385202`: 75-test macOS run (PR #4); Prayogshala GPU-lab run (report Section 7.5), notebook cells typed by Claude in my lab session | Read and can explain each rule change and test. Claude ran the probes (4/12 → 12/12) and the suite (59 passed; 2 pre-existing failures caused by the offline embedder stand-in) in its sandbox, where MiniLM could not be downloaded. I re-ran pytest and the probe with MiniLM on my Mac: `evidence/test-results/pytest_results_pritish_macos.txt`. | `10-12-2026` |
| Siddarth | `2025aa05446` | Claude Code: review, code, tests, Git | `f4582df`: write guard, history fix, turn retry, tests, `LIM` probes, contribution entries | Questioned how the guard and retry behave and chose to add the retry. Claude ran the tests (28 passed); | `10-12-2026` |
| Abhinav | `2025aa05473` | Google Antigravity (implementation agent, prompt above); Claude (submission audit, report assembly from repository evidence, diagram rendering; drafting the RAG fixes, integration fixes, tests and the `repository.py` review) | Bootstrap commits `5a4e6bd`–`e298019` (Antigravity, not claimed as individual work). Claude drafted `c8db46b` (stem matching, citation list = chunks used), `7531c55` (strict citation tokens), `1732142` (crop name ignored in sentence ranking), `326dfe0` (HTTP 409, pending-question fix, LIM-02/03 labels), their 7 tests and `docs/reviews/abhinav_review_repository_state.md` | Assisted verification: Claude ran Ruff and the tests that do not need MiniLM in its sandbox (MiniLM download blocked), plus the new orchestrator/API tests with the offline hashed embedder. Personal verification: I reviewed the diffs of PRs #5 and #6 before merging them with merge commits, and the integrated run on my Mac with MiniLM (`evidence/test-results/pytest_results_integrated_20261210.txt`, commit `50a9886`) passed 82 tests; I checked that SC-01 turn 3 now includes the crown-root-initiation sentence and that LIM-03 keeps the original question. | Abhinav Mandloi, `10-12-2026` |
