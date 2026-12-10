# Team Contribution & Ownership Matrix — Group 92 (P35)

> **Integrity Note:** The first five repository commits (`5a4e6bd`, `b9781ee`, `203b368`, `6d4435a`, `e298019`) contain code, tests, docs and evidence generated with an AI coding assistant (Google Antigravity, see `docs/ai_use_disclosure.md`) and were committed by Abhinav Mandloi under his own Git identity. They are bootstrap commits and are **not** claimed as any individual member's contribution. Each member must review, adapt or extend, test and commit their assigned component under their own Git identity, record a cross-module review, and demonstrate it in the Microsoft Stream recording before submission.

## How to Commit Your Part
1. Abhinav (repo owner) adds you under GitHub **Settings → Collaborators → Add people**; accept the email invite.
2. Set your own `git config user.name` / `user.email` so the commit is attributed to you.
3. Clone, create a branch, change and test your component, push, and open a pull request reviewed by another member.

Full steps (including the fork-and-PR route) are in [README §9](README.md#9-giving-group-members-commit-access); everything still open is in [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md).

## Group Members & Project Number Basis
- **Group ID:** Group_92
- **Allotted Topic:** P35 — *Agricultural Knowledge Navigator* (`(5029 + 5686 + 5446 + 5473) mod 50 + 1 = 35`)

## Editable Four-Member Assignment Matrix

| Member | BITS ID | Assigned Component & Files/Functions | Assigned Tests | Cross-Module Review Target | Real Student Commit ID(s) | Technical Challenge Resolved | Video Timestamp |
|---|---|---|---|---|---|---|---|
| **Ravi** | `2025aa05029` | **API Layer & Configuration** (`src/agri_navigator/api.py`, `config.py`, `schemas.py`: `create_app`, `/health`, `/sessions`, `/chat`, Pydantic contracts) | `tests/test_api.py`, `tests/test_config.py` (startup, settings overrides, invalid requests and state preservation) | Review `orchestrator.py` & `repository.py` | `a85d672` | Fixed ignored Python settings overrides and moved storage/model initialization to application startup. | `TODO: mm:ss–mm:ss (video)` |
| **Pritish** | `2025aa05686` | **Orchestrator & Safety Guardrails** (`src/agri_navigator/orchestrator.py`, `domain_data.py`: `extract_unsupported_crop`, `is_prescriptive_request`; `scripts/probe_guardrails.py`) | `tests/test_orchestrator.py`, `tests/test_negative_cases.py` (33 guardrail cases) | Reviewed `retrieval.py` & `grounded_answer.py`: [`docs/reviews/pritish_review_retrieval_grounded_answer.md`](docs/reviews/pritish_review_retrieval_grounded_answer.md) | `39f6392`, `1549d2e`, `c34dcb1`, `a475c09`, `f292f38`, `3385202` | Keyword rules read symptom colours/textures as crops ("orange pustules" on wheat refused as crop *orange*) and missed paraphrased dosage requests ("how much fertilizer per acre", "which fungicide is best"); rewrote the rules (crop words need crop context; prescriptive = quantity cue + farm input, or product choice). Probes 4/12 → 12/12, 33 new tests; a follow-up check against the original rules caught and fixed a regression (`c34dcb1`). | `TODO: mm:ss–mm:ss (video)` |
| **Siddarth** | `2025aa05446` | **SQLite State & Scripts** (`repository.py`, `run_scenarios.py`) | `tests/test_repository.py`, `tests/test_state_continuity.py` | Review `api.py` & `domain_data.py` | `f4582df` | Overlapping messages could overwrite each other; added a turn check with up to 3 retries| `TODO: mm:ss–mm:ss (video)` |
| **Abhinav** | `2025aa05473` | **L6 Semantic Retrieval & L7–L8 Grounded RAG** (`src/agri_navigator/retrieval.py`, `grounded_answer.py`, `scripts/initialise_data.py`, `data/raw/*.md`) | `tests/test_retrieval_and_rag.py` (`test_semantic_retrieval_returns_relevant_section_with_crop_filter`, `test_citation_validator_rejects_missing_or_hallucinated_citations`) | Reviewed Siddarth's `repository.py` and its API integration: [`docs/reviews/abhinav_review_repository_state.md`](docs/reviews/abhinav_review_repository_state.md) | `c8db46b`, `7531c55`, `1732142` (PR #5); `326dfe0` (PR #6) | Answers lost key facts and listed unused sources: exact-word sentence ranking dropped the crown-root sentence ("stages" vs "stage", review R-1) and the answer cited a chunk it never showed (R-2); added stem matching and built citations from the chunks actually written. Tightened `validate_citations` so malformed tokens such as `[DOC-WHEAT-01#sec-999junk]` or unclosed brackets no longer pass. Integration fixes from the team review: HTTP 409 instead of 500 after exhausted session retries, and the pending crop question is kept after a non-crop reply. 7 new tests. | `TODO: mm:ss–mm:ss (video)` |

## Individual Contribution Declaration
We declare that the identified contributions are accurate, code and evaluation evidence are authentic, AI assistance is disclosed, and every member can explain and reproduce their own work.

| Member | BITS ID | Owned Source Files / Tasks | Commit IDs / Evidence | Signature / Date |
|---|---|---|---|---|
| Ravi | `2025aa05029` | API startup and configuration fixes; API/configuration regression tests | `a85d672` | Ravi Kumar V, `11-12-2026` |
| Pritish | `2025aa05686` | Guardrail rules in `domain_data.py`, 33 tests, guardrail probe script and before/after evidence, cross-module review (AI-assisted) | `39f6392`, `1549d2e`, `c34dcb1`, `a475c09`, `f292f38`, `3385202` | Pritish Joshi, `10-12-2026` |
| Siddarth | `2025aa05446` | State persistence, turn retry, repository tests, scenario probes (AI-assisted) | `f4582df`, PR #1 | Siddarth Sajeev, `10-12-2026` |
| Abhinav | `2025aa05473` | `grounded_answer.py` sentence selection, citation list and citation validation; API 409 mapping and pending-question fix; 7 tests; review of `repository.py` (AI-assisted) | `c8db46b`, `7531c55`, `1732142`, `326dfe0`, PRs #5 and #6 | Abhinav Mandloi, `10-12-2026` |

## API and configuration changes

The API already existed in the shared starting code. This change focuses on two
problems found while reviewing how it starts and how tests configure it:

- Python settings such as `sqlite_path=...` could be ignored because the fields
  had environment-variable aliases. Allowing field names makes those overrides
  work and keeps temporary test storage separate from the default database.
- Importing the API used to initialize the database and embedding model straight
  away. Initialization now happens during application startup. The test fixture
  and scenario runner use a context-managed `TestClient` so startup runs properly.

The added tests cover settings precedence, invalid configuration, startup timing,
invalid chat payloads, unknown-session traces and preservation of a pending crop
clarification when a message is rejected. Existing API behavior is retained:
malformed payloads return 422, invalid message content returns 400, and an unknown
session returns 404.

Assisted verification on 10 December 2026 (Ravi's branch at `a85d672`, before integration): all 34 tests passed using Python
3.11.7 and the cached sentence-transformer model with network access disabled.
`ruff check src tests scripts` and `git diff --check` also passed. The full pytest
output is saved in `evidence/test-results/ravi_api_config_pytest.txt`.
The scenario runner also completed all seven scenarios with the expected HTTP
statuses using temporary storage; the existing team transcripts were preserved.
