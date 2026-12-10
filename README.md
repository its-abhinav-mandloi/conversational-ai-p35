# P35: Agricultural Knowledge Navigator

**Course:** Conversational AI (`S1-26_AIMLCZG521`) — Assignment 1, Phase I  
**Group:** Group_92  
**Project number:** `((5029 + 5686 + 5446 + 5473) mod 50) + 1 = (21634 mod 50) + 1 = 35` -> **P35**

A FastAPI chatbot that answers crop-care questions from a small set of synthetic educational documents. If a question doesn't say which crop, it asks, and answers the original question once the user replies. Answers cite the document sections they use (`[DOC-ID#sec-N]`). It refuses dosage and spray-schedule requests and questions the documents don't cover. It runs locally and needs no API key.

---

## 1. What is implemented (L1–L3 + L6, L7–L8)
- **L1–L3 conversation workflow:**
  - Input cleaning and checks (`normalize_user_input`), a typed response (`ChatResponse`), and one action chosen per turn: `CLARIFY_CROP`, `RETRIEVE_AND_ANSWER`, `REFUSE_PRESCRIPTIVE_REQUEST`, `REFUSE_INSUFFICIENT_EVIDENCE` or `GREET_OR_HELP`.
  - Session state in SQLite (`active_crop_type`, `pending_clarification`, `pending_query`, recent messages), saved in one transaction per turn, and a JSON `TurnTrace` for every turn.
- **L6 semantic retrieval:**
  - The `6` documents in `data/raw/` are split into `24` sections.
  - The sections are embedded locally with `sentence-transformers/all-MiniLM-L6-v2` and stored in Chroma (`data/processed/chroma_db`). A search returns the top 4 sections, filtered by crop, and keeps only matches with similarity of at least `0.32`. A `hashed-local` embedder is available for machines that can't download the model.
- **L7–L8 grounded RAG:**
  - The default `local-only` mode writes the answer from the retrieved sections, with no API key. The optional `openai` and `ollama` modes fall back to `local-only` when they are not available.
  - Citations are checked after the answer is written (`validate_citations`), and every answer ends with a note that it is educational, not a prescription.

---

## 2. Repository Structure
```text
├── src/agri_navigator/
│   ├── api.py               # FastAPI routes (/health, /sessions, /chat, /docs)
│   ├── config.py            # Settings from environment variables
│   ├── schemas.py           # Typed request, response, citation, and trace models
│   ├── orchestrator.py      # Picks the action for each turn and checks the response
│   ├── retrieval.py         # L6 chunking, embeddings, Chroma index and search
│   ├── grounded_answer.py   # L7-L8 answer writing and citation checks
│   ├── repository.py        # SQLite storage
│   └── domain_data.py       # Crop names and guardrail rules
├── data/raw/                # 6 synthetic educational documents (CC0-1.0)
├── scripts/
│   ├── initialise_data.py   # Builds the SQLite database and the Chroma index
│   ├── run_scenarios.py     # Runs SC-01..SC-05, NEG-01..NEG-02 and LIM-01..LIM-04
│   └── probe_guardrails.py  # 12 guardrail probes through the API (evidence/guardrail_probes/)
├── tests/                   # pytest suite (82 tests)
├── evidence/                # Test logs, scenario transcripts, probe runs, Prayogshala run
├── docs/                    # Scope, architecture, use cases, tech choices, provenance, AI disclosure
└── report/                  # Phase I report (Markdown source + PDF), figures, template
```

---

## 3. Setup
- Python **3.11+** (tested on Python 3.11 and 3.12)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

*(If `uv` is installed: `uv venv .venv && source .venv/bin/activate && uv pip install -r requirements.txt`.)*

---

## 4. Building the index and running the server

1. **Build the SQLite database and the Chroma index:**
```bash
python scripts/initialise_data.py
```

2. **Start the server:**
```bash
PYTHONPATH=src uvicorn agri_navigator.api:app --host 127.0.0.1 --port 8000
```

Swagger UI: `http://127.0.0.1:8000/docs`.

The database and the index are set up when the app starts, not when `agri_navigator.api`
is imported. In tests and scripts, use `with TestClient(create_app(settings)) as client:`
so that the startup step runs. `Settings` accepts Python field names (for example
`sqlite_path=...`) as well as the environment variables (`AGRI_SQLITE_PATH`); values
passed in code win over the environment.

---

## 5. Trying the API (the crop question over two turns)

```bash
# 1. Check that the server is up
curl -s http://127.0.0.1:8000/health | python3 -m json.tool

# 2. Create a session
SESSION_ID=$(curl -s -X POST http://127.0.0.1:8000/sessions | python3 -c "import sys,json; print(json.load(sys.stdin)['session_id'])")

# 3. Turn 1: no crop named, so the bot asks which crop (CLARIFY_CROP)
curl -s -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION_ID\", \"message\": \"Why are lower leaves turning yellow?\"}" | python3 -m json.tool

# 4. Turn 2: reply "wheat"; the bot answers the saved question with wheat citations
curl -s -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION_ID\", \"message\": \"wheat\"}" | python3 -m json.tool

# 5. Look at the trace saved for each turn
curl -s http://127.0.0.1:8000/sessions/$SESSION_ID/traces | python3 -m json.tool
```

---

## 6. Scenarios, tests and lint

```bash
# Run the 5 scenarios, 2 negative cases and 4 limitation probes (writes evidence/transcripts/)
python scripts/run_scenarios.py

# Tests
pytest -v

# Lint
ruff check src tests scripts
```

### Where the evidence is
- Scenario transcripts and JSON traces: [`evidence/transcripts/latest_scenarios.md`](evidence/transcripts/latest_scenarios.md) and [`evidence/transcripts/latest_scenarios.json`](evidence/transcripts/latest_scenarios.json)
- Final pytest run (82 passed): [`evidence/test-results/pytest_results_integrated_20261210.txt`](evidence/test-results/pytest_results_integrated_20261210.txt); earlier runs are in the same folder
- Run on the BITS Prayogshala GPU lab (82 tests passed, scenarios, 12/12 guardrail probes, live API session): [`evidence/prayogshala/README.md`](evidence/prayogshala/README.md)
- Design documents: [`docs/architecture.md`](docs/architecture.md), [`docs/use_cases.md`](docs/use_cases.md), [`docs/project_scope.md`](docs/project_scope.md)

---

## 7. Safety, limits and AI use
- **Not prescriptive:** answers are educational summaries. The bot refuses requests for doses, mixing ratios, spray schedules or product choices.
- **Small corpus:** five crops (`wheat`, `rice`, `tomato`, `maize`, `potato`) plus general soil, irrigation and IPM basics. Other crops and unrelated topics are refused with no citations.
- **Offline:** runs offline in `AGRI_LLM_MODE=local-only` once `all-MiniLM-L6-v2` has been downloaded. The `openai` and `ollama` modes are off unless configured, and fall back to `local-only` if they are not available.
- **AI use:** see [`docs/ai_use_disclosure.md`](docs/ai_use_disclosure.md).

---

## 8. Before submitting
All four members have committed their parts under their own Git identity (see [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md)). What is still open is listed in [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md): mainly the 12–20 minute group video on Microsoft Stream (timestamps in report Section 8, link in [`STREAM_LINK.txt`](STREAM_LINK.txt) and report Section 9), the final PDF rebuild and tag, and the single ZIP for the LMS.

---

## 9. Giving Group Members Commit Access
The repository is owned by a personal GitHub account, so only the owner can add people.

**Owner (one-time):**
1. Open `https://github.com/its-abhinav-mandloi/conversational-ai-p35/settings/access` (repo **Settings → Collaborators** → **Add people**).
2. Search each teammate's GitHub username or email and send the invite. On a personal repo every collaborator gets write (push) access.
3. Invites expire after 7 days; resend from the same page if needed.

**Each teammate:**
1. Accept the invite from the email or from `https://github.com/its-abhinav-mandloi/conversational-ai-p35/invitations`.
2. Set your own Git identity once, so the commits count as yours:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your-github-or-bits-email"
   ```
3. Clone, work on a branch, and push:
   ```bash
   git clone https://github.com/its-abhinav-mandloi/conversational-ai-p35.git
   cd conversational-ai-p35
   git checkout -b <yourname>/<component>
   # edit, then run: pytest -q && ruff check src tests scripts
   git commit -am "feat(<component>): <what you changed>"
   git push -u origin <yourname>/<component>
   ```
4. Open a pull request on GitHub and ask another member to review it (this doubles as the cross-module review in `CONTRIBUTIONS.md`). Merge into `main` after review.

GitHub asks for a personal access token or SSH key instead of a password when pushing over HTTPS; `gh auth login` sets this up.

**Without collaborator access:** a teammate can fork the repo, push to their fork and open a pull request; the commit keeps their authorship when it is merged (use "Rebase and merge" or "Create a merge commit", not "Squash", to keep each author's commits).
