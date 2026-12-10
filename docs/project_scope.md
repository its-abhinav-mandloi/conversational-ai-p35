# Project scope — P35: Agricultural Knowledge Navigator

## 1. Group and project number
- **Group:** Group_92
- **Repository:** `conversational-ai-p35`
- **Project:** **P35**

| Member | BITS ID | Last 4 digits |
|---|---|---|
| Ravi | `2025aa05029` | `A = 5029` |
| Pritish | `2025aa05686` | `B = 5686` |
| Siddarth | `2025aa05446` | `C = 5446` |
| Abhinav | `2025aa05473` | `D = 5473` |

**Calculation:**
- `A + B + C + D = 5029 + 5686 + 5446 + 5473 = 21634`
- `21634 mod 50 = 34`
- `P = 34 + 1 = 35` -> **P35**

## 2. The assignment (Appendix A, P35)
- **Title:** P35 — *Agricultural Knowledge Navigator*
- **Task from Appendix A:** "Retrieve from permitted crop-care educational documents, ask clarification about crop type and give cited, non-prescriptive information." (`L6`, `L7–L8`)
- **Suggested stack:** Python, Chroma, LLM. By default we write answers locally (`local-only` mode), so no LLM API key is needed.
- **What we built:**
  - **Core workflow (L1–L3):** input checks, one action chosen per turn from a fixed set, a typed response, session state that is read and updated every turn (so a question can wait for the crop to be named), a JSON trace for every turn, and error handling.
  - **Capability 1 — L6 semantic retrieval:** the documents are split into sections, embedded locally with `sentence-transformers` (`all-MiniLM-L6-v2`) and stored in Chroma on disk. A search returns the top 4 sections, filtered by crop, and keeps only those with similarity of at least 0.32. Each section has a fixed ID such as `DOC-WHEAT-01#sec-2`.
  - **Capability 2 — L7–L8 grounded RAG:** answers use only the retrieved sections and cite them inline as `[DOC-ID#sec-N]`. The citations are checked after the answer is written, every answer says it is educational and not a prescription, and the bot refuses when no section passes the threshold.

## 3. Users and problem
- **Users:** agriculture students, extension trainees, small farmers who want general crop-care information, and instructors or evaluators testing grounded Q&A.
- **Problem:** a question such as *"Why are my leaves turning yellow?"* or *"How should irrigation be managed during flowering?"* can't be answered well without knowing the crop. A free-form chatbot may also make up chemical doses or advice that no source supports. Our assistant asks for the crop when it is missing, searches a fixed set of educational documents, and gives a short answer with citations and no treatment instructions. If the documents don't cover the question, it says so.
- **Why a conversation:** the user can name the crop in the next message without typing the question again, and can ask follow-up questions about the same crop.

## 4. Scope
### In scope (Phase I)
- A synthetic educational corpus for five crops (`wheat`, `rice`, `tomato`, `maize`, `potato`) plus one general document on soil, irrigation and IPM.
- Asking for the crop, and remembering the active crop for each `session_id` in SQLite.
- Semantic search with Chroma and `sentence-transformers`, with a score threshold and a crop filter.
- Cited, non-prescriptive answers in `local-only` mode. The `openai` and `ollama` modes are optional, and their answers go through the same citation check.
- Refusals for unsupported crops, off-topic questions, requests for pesticide or chemical doses, and weak search matches.

### Out of scope
- **Phase II (L9–L16) features:** no multi-agent planning, live weather or soil-sensor data, escalation to extension officers, evaluation dashboards, or ticket and booking actions.
- **Prescriptive advice:** no pesticide, fungicide or fertilizer product names, chemical doses or mixing ratios, legal or compliance decisions, or financial and market advice.
- **Web search:** answers come only from the documents in `data/raw/`.

## 5. Success criteria
1. **Asking for the crop:** a question with no crop (e.g. *"yellowing lower leaves"*) gets `CLARIFY_CROP`, and the question is saved in SQLite as `pending_query`. When the user replies with a crop, the next turn answers the saved question (`RETRIEVE_AND_ANSWER`).
2. **Citations:** every answer cites at least one section from the search results with cosine similarity of at least 0.32, and the trace shows `citation_validation_passed: true`.
3. **Refusals:** questions about crops or topics the documents don't cover (e.g. *"dragon fruit pruning in arid zones"*, *"quantum computing"*) and requests for chemical doses get a refusal (`REFUSE_INSUFFICIENT_EVIDENCE` or `REFUSE_PRESCRIPTIVE_REQUEST`) with no citations.
4. **Runs without API keys:** the server, the scenario runner (`scripts/run_scenarios.py`) and the whole pytest suite pass in `AGRI_LLM_MODE=local-only`. The MiniLM model has to be downloaded once.

## 6. Phase II idea (plan only, not built in Phase I)
- **Region-aware answers and expert referral:** tag the documents by region and agro-climatic zone, ask for the user's region and soil conditions before answering, pass difficult cases to a human extension officer, and score how faithful each answer is to its sources automatically (L9–L16).
