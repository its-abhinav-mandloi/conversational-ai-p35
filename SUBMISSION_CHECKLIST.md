# Phase I Submission Checklist — Group_92 (P35)

Code, tests, evidence, commits, declarations, the group video, its timestamps and the
Stream link are in place. Still open: Ravi's and Siddarth's cross-module review notes,
boxes 1 and 3 of the checklist in report Section 10.3, and the ZIP upload to the LMS.

**Submit one ZIP to the LMS.** It must contain the final PDF and all supporting
material. Uploading only the PDF or uploading the files separately does not meet
the supplied LMS instructions.

## Team tasks

| # | Task | Who | Where it goes | Status |
|---|---|---|---|---|
| 1 | Add Ravi, Pritish and Siddarth as collaborators (README §9) | Abhinav (repo owner) | GitHub → Settings → Collaborators | Done |
| 2 | Accept the invite, set own `git config user.name/email` | Each teammate | — | Done |
| 3 | Review, adapt/extend and commit your assigned component under your own identity | All four | `CONTRIBUTIONS.md` matrix | Done |
| 4 | Do the cross-module review (PR review or review notes) | All four | `CONTRIBUTIONS.md`, report §8 | Pritish and Abhinav done; Ravi and Siddarth open |
| 5 | Choose the group coordinator | Team | Report §1 cover table | Done (Abhinav Mandloi) |
| 6 | Record the 12–20 min Microsoft Stream demo, every member presenting their part; set faculty viewing permission | Team | `STREAM_LINK.txt`, report §9 | Done: `Group_92_A1_PhaseI_P35_Demo.MP4` in Abhinav's BITS OneDrive; the link opens for another BITS account |
| 7 | Fill commit IDs, "technical challenge resolved" and video timestamps | Each member | `CONTRIBUTIONS.md`, report §8 | Done |
| 8 | Write and sign your individual AI-use declaration | Each member | `docs/ai_use_disclosure.md`, report §10.5 | Done (all four) |
| 9 | Fill "Manual verification and changes by the team" and tick the team verification checklist | Team | report §10.3–10.4 | Manual verification done (all four); checklist boxes 1 and 3 open |
| 10 | Sign the individual contribution declaration | Each member | `CONTRIBUTIONS.md` | Done (all four) |
| 11 | Rebuild the PDF after the edits, move the `assignment-1` tag to the final commit, and include `Group_92_A1_PhaseI_Report.pdf` in the final ZIP | Abhinav | see "Rebuilding the PDF" | PDF rebuilt with the timestamps and link; tag moves after the merge |
| 12 | Package the final files into one ZIP, extract and check it, then upload that ZIP to the LMS and verify the receipt | Coordinator | See "Final ZIP" below | Open |

## Available evidence

- L1–L3 workflow, L6 semantic retrieval, L7–L8 grounded RAG with citation validation and refusals (`src/agri_navigator/`).
- Integrated run on `53860d0` after merging PRs #1–#6: **82 passed** with MiniLM on macOS, Ruff passed (`evidence/test-results/pytest_results_integrated_20261210.txt`). Earlier runs: 20 (9 Dec, bootstrap code), 34 (Ravi's branch, `ravi_api_config_pytest.txt`), 61 (Pritish's branch, `pytest_results_pritish_macos.txt`), 75 (after PRs #1–#4, `pytest_results.txt`).
- Five scenarios, two negative scenarios and four limitation probes executed with real outputs (`evidence/transcripts/`); final re-run on 10 Dec 2026 after PRs #1–#6 (`scenarios_20261210T182246Z.md`), with the same actions, refusals and top citations as the first run.
- Live API run evidence: `evidence/transcripts/live_api_session_20261209.txt`, Swagger UI and trace screenshots in `report/figures/`.
- Run on the BITS Prayogshala GPU lab (NVIDIA A40) on the tagged code `2ac68b8`, as lab support asked: 82 tests passed, scenarios re-run with the same results, 12/12 guardrail probes, live API session; logs, notebook and screenshots in `evidence/prayogshala/` and `report/figures/prayogshala_*` (report Section 7.5).
- Architecture and data-flow diagrams, scope, use cases, technology choices, data provenance, AI-use disclosure (`docs/`).
- Report Markdown and an earlier PDF (`report/Group_92_A1_PhaseI_Report.*`). Rebuild and inspect the PDF after the final edits; verify the remote `assignment-1` tag after integration.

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

## Final ZIP — coordinator's checks

- [ ] Confirm the project calculation in the report:
  `(5029 + 5686 + 5446 + 5473) mod 50 + 1 = 35`.
- [ ] Check D1–D5: five distinct use cases, two annotated diagrams, runnable code,
  five functional and two negative/edge executions with expected/actual results,
  limitations, and evidence for all four members.
- [ ] Confirm each member has a tested code component, an experimental or review
  artifact, a cross-module review, an individual AI-use declaration and demo time.
- [ ] Confirm the coordinator's name and all declarations are complete. Search
  the final report and contribution records for `TEAM-TO-FILL`, `Pending`,
  `mm:ss` and `REPLACE-WITH`; replace unresolved submission fields with real details.
- [ ] Upload the combined 12–20 minute screen-and-voice recording to Microsoft
  Stream. Check playback and faculty access. Put the same URL in `STREAM_LINK.txt`
  and report section 9.
- [ ] Rebuild the PDF from the final report source, inspect every page, and check
  that its commit references and video timestamps match the repository and video.
- [ ] Integrate the final changes and set `assignment-1` to the agreed submission
  commit. Build the package from that same final source snapshot.
- [ ] Create a folder such as `Group_92_A1_PhaseI` containing:
  `report/` (final PDF and figures), `src/`, `tests/`, `scripts/`, `data/raw/`,
  `evidence/`, `docs/`, `README.md`, `requirements.txt`, `pyproject.toml`,
  `.env.example`, `CONTRIBUTIONS.md`, `STREAM_LINK.txt` and the representative
  AI implementation prompt. Keep the GitHub URL and startup instructions in README.
- [ ] Exclude `.venv/`, `.git/`, caches, generated local databases, real `.env`
  files and credentials. Include the synthetic source data needed to rebuild storage.
- [ ] Compress that folder into `Group_92_A1_PhaseI.zip`. Extract a fresh copy,
  open the PDF and check that code, data, evidence and both links are present.
- [ ] Upload the single ZIP to the correct LMS assignment before its displayed
  deadline. Confirm that the upload is submitted, not merely saved as a draft.

The PDF rebuild, tag update and LMS upload are the last steps, after the video.
