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
| **Ravi** | `2025aa05029` | **API Layer & Configuration** (`src/agri_navigator/api.py`, `config.py`, `schemas.py`: `create_app`, `/health`, `/sessions`, `/chat`, Pydantic contracts) | `tests/test_api.py`, `tests/test_config.py` (startup, settings overrides, invalid requests and state preservation) | Review `orchestrator.py` & `repository.py` | `a85d672` | Fixed ignored Python settings overrides and moved storage/model initialization to application startup. | `[mm:ss–mm:ss]` |
| **Pritish** | `2025aa05686` | **Orchestrator & Safety Guardrails** (`src/agri_navigator/orchestrator.py`, `domain_data.py`: `normalize_user_input`, `AgriNavigatorOrchestrator.handle_turn`, prescriptive/out-of-scope rules) | `tests/test_orchestrator.py`, `tests/test_negative_cases.py` | Review `retrieval.py` & `grounded_answer.py` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[mm:ss–mm:ss]` |
| **Siddarth** | `2025aa05446` | **SQLite State Continuity & Scripts** (`src/agri_navigator/repository.py`, `scripts/run_scenarios.py`: `SQLiteRepository`, `record_turn`, `get_traces`) | `tests/test_state_continuity.py` (`test_clarification_flow_preserves_pending_query_and_resolves_on_crop_reply`) | Review `api.py` & `domain_data.py` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[mm:ss–mm:ss]` |
| **Abhinav** | `2025aa05473` | **L6 Semantic Retrieval & L7–L8 Grounded RAG** (`src/agri_navigator/retrieval.py`, `grounded_answer.py`, `scripts/initialise_data.py`, `data/raw/*.md`) | `tests/test_retrieval_and_rag.py` (`test_semantic_retrieval_returns_relevant_section_with_crop_filter`, `test_citation_validator_rejects_missing_or_hallucinated_citations`) | Review `orchestrator.py` & `tests/test_negative_cases.py` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[mm:ss–mm:ss]` |

## Individual Contribution Declaration
We declare that the identified contributions are accurate, code and evaluation evidence are authentic, AI assistance is disclosed, and every member can explain and reproduce their own work.

| Member | BITS ID | Owned Source Files / Tasks | Commit IDs / Evidence | Signature / Date |
|---|---|---|---|---|
| Ravi | `2025aa05029` | API startup and configuration fixes; API/configuration regression tests | `a85d672` | [TEAM-TO-FILL] |
| Pritish | `2025aa05686` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` |
| Siddarth | `2025aa05446` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` |
| Abhinav | `2025aa05473` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` | `[TEAM-TO-FILL]` |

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

Assisted verification on 10 December 2026: all 34 tests passed using Python
3.11.7 and the cached sentence-transformer model with network access disabled.
`ruff check src tests scripts` and `git diff --check` also passed. The full pytest
output is saved in `evidence/test-results/ravi_api_config_pytest.txt`.
The scenario runner also completed all seven scenarios with the expected HTTP
statuses using temporary storage; the existing team transcripts were preserved.
