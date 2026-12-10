# Run on the BITS Prayogshala GPU lab — 10 Dec 2026

As the course lab support asked, the code was run in the BITS Prayogshala virtual lab
(GPU Lab Session "CONVERSATIONAL AI - AIMLCZG521"), not on a laptop. The run used a
JupyterLab notebook on the lab pod.

| Item | Value |
|---|---|
| Date (UTC) | Thu 10 Dec 2026, 19:19–19:26 |
| Pod hostname | `1a99b3814d2b` |
| GPU | NVIDIA A40, 46 068 MiB, driver 595.112.07, CUDA 13.2 |
| Python / torch | Python 3.12.3, torch 2.8.0+cu128 (`torch.cuda.is_available()` = True) |
| Libraries | sentence-transformers 6.3.0, chromadb 1.5.9, fastapi 0.167.0 |
| Code | fresh `git clone --branch assignment-1` = commit `2ac68b8` (main after PR #11) |
| Embedder | `sentence-transformers/all-MiniLM-L6-v2` on `cuda:0`, `AGRI_LLM_MODE=local-only` |

## Results

| Step (notebook cell) | Command | Result | File |
|---|---|---|---|
| 1 | `date`, `hostname`, `nvidia-smi`, `python3 --version` | A40 visible, no other GPU processes | `group92_p35_prayogshala_run.ipynb` (cell 1) |
| 2–3 | `git clone`, `pip install -r requirements.txt`, library and CUDA check | install finished; CUDA available | notebook cells 2–3 |
| 4 | `python3 -m pytest -v` | **82 passed** in 14.40 s | `pytest_prayogshala.txt` |
| 5 | `python3 scripts/run_scenarios.py` | 5 scenarios, 2 negative scenarios, 4 limitation probes | `scenarios_run.txt`, `../transcripts/scenarios_20261210T192157Z.{md,json}` |
| 5 | `python3 scripts/probe_guardrails.py --label prayogshala` | **12/12** probes passed | `probe_run.txt`, `../guardrail_probes/guardrail_probe_prayogshala_20261210T192207Z.{md,json}` |
| 7 | `uvicorn agri_navigator.api:app` on port 8000, then HTTP calls with `httpx` | `/health` ok (24 chunks), `CLARIFY_CROP` → `wheat` → `RETRIEVE_AND_ANSWER` citing `DOC-WHEAT-01#sec-2`, `#sec-3` | `api_session.txt` |
| 8 | summary of the above | — | notebook cell 8 |

The scenario run matches the previous MiniLM run on macOS (`scenarios_20261210T182246Z`):
the same actions, refusals, citations and candidate order in every turn. Similarity
scores differ by at most 0.0001 (CPU vs GPU arithmetic); session IDs, timestamps and
latencies differ as expected. Because `run_scenarios.py` always rewrites
`latest_scenarios.{md,json}`, those two files now hold this lab run.

## Notes

- The lab pod is deleted when the session stops, so the files were packed into one
  archive on the pod (`prayogshala_evidence.tar.gz`, SHA-256
  `af5a61482517b079e88dfd952cc5c667ef637edbcefa8ab4c9179fde402427da`), copied out,
  and the checksum was checked before the session was stopped.
- The logs are unedited; `pytest_prayogshala.txt` still contains pytest's colour codes.
- The pod exposes only the JupyterLab port, so the API was called from inside the
  notebook rather than through Swagger UI in a browser. The Swagger UI and trace
  screenshots in report Section 5.3 are from the 9 Dec run on macOS.
- Screenshots of this run: `report/figures/prayogshala_*.png|jpg` (report Section 7.5).
