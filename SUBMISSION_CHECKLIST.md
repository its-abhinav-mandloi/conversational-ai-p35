# Phase I Submission Checklist — Group_92 (P35)

Everything below the line **"Done in the repository"** is already in place. The items under **"Needs the team"** cannot be done by tooling: they need a person's own account, voice, signature or judgement. Search the repo for `[TEAM-TO-FILL]` to find every slot (`grep -rn "TEAM-TO-FILL" --include=*.md .`).

## Needs the team
| # | Task | Who | Where it goes |
|---|---|---|---|
| 1 | Add Ravi, Pritish and Siddarth as collaborators (README §9) | Abhinav (repo owner) | GitHub → Settings → Collaborators |
| 2 | Accept the invite, set own `git config user.name/email` | Each teammate | — |
| 3 | Review, adapt/extend and commit your assigned component under your own identity | All four | `CONTRIBUTIONS.md` matrix |
| 4 | Do the cross-module review (PR review or review notes) | All four | `CONTRIBUTIONS.md`, report §8 |
| 5 | Choose the group coordinator | Team | Report §1 cover table |
| 6 | Record the 12–20 min Microsoft Stream demo, every member presenting their part; set faculty viewing permission | Team | `STREAM_LINK.txt`, report §9 |
| 7 | Fill commit IDs, "technical challenge resolved" and video timestamps | Each member | `CONTRIBUTIONS.md`, report §8 |
| 8 | Write and sign your individual AI-use declaration | Each member | `docs/ai_use_disclosure.md`, report §10.5 |
| 9 | Fill "Manual verification and changes by the team" and tick the team verification checklist | Team | report §10.3–10.4 |
| 10 | Sign the individual contribution declaration | Each member | `CONTRIBUTIONS.md` |
| 11 | Rebuild the PDF after the edits, move the `assignment-1` tag to the final commit, and upload `Group_92_A1_PhaseI_Report.pdf` | Abhinav | see "Rebuilding the PDF" |

## Done in the repository
- L1–L3 workflow, L6 semantic retrieval, L7–L8 grounded RAG with citation validation and refusals (`src/agri_navigator/`).
- 20 pytest tests passing and `ruff check` clean (re-run 9 Dec 2026 on macOS: `evidence/test-results/pytest_results.txt`).
- Five scenarios plus two negative scenarios executed with real outputs (`evidence/transcripts/`), re-run on 9 Dec 2026 with identical actions, answers and citations.
- Live API run evidence: `evidence/transcripts/live_api_session_20261209.txt`, Swagger UI and trace screenshots in `report/figures/`.
- Architecture and data-flow diagrams, scope, use cases, technology choices, data provenance, AI-use disclosure (`docs/`).
- Report Markdown and PDF (`report/Group_92_A1_PhaseI_Report.*`), tag `assignment-1`.

## Rebuilding the PDF
The PDF is printed from the Markdown with headless Chrome:
```bash
python3 -m venv /tmp/mdenv && /tmp/mdenv/bin/pip install markdown
/tmp/mdenv/bin/python scripts/build_report_pdf.py
```
Then move the tag to the final commit and push it:
```bash
git tag -f assignment-1 && git push -f origin assignment-1
```
