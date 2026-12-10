---
title: "Group_92 — Assignment 1 Phase I Technical Report"
subtitle: "P35: Agricultural Knowledge Navigator"
---

# 1. Cover Page

| Item | Detail |
|---|---|
| Course | Conversational AI (S1-26_AIMLCZG521) |
| Assignment | Assignment 1 — Phase I: Conversational AI System Design and Core Implementation |
| Group ID | Group_92 |
| Allotted project | P35 — Agricultural Knowledge Navigator |
| Group coordinator | Abhinav Mandloi |
| Repository | `https://github.com/its-abhinav-mandloi/conversational-ai-p35` (tag `assignment-1`) |

| Student name | BITS ID (registration no.) | Last 4 digits |
|---|---|---|
| Ravi Kumar V | 2025aa05029 | 5029 |
| Pritish Joshi | 2025aa05686 | 5686 |
| Siddarth Sajeev | 2025aa05446 | 5446 |
| Abhinav Mandloi | 2025aa05473 | 5473 |

**Project number computation.** A + B + C + D = 5029 + 5686 + 5446 + 5473 = 21634; 21634 mod 50 = 34; P = 34 + 1 = 35, so the allotted project is **P35 — Agricultural Knowledge Navigator** ("Retrieve from permitted crop-care educational documents, ask clarification about crop type and give cited, non-prescriptive information", L6, L7–L8).

# 2. Abstract and Objective

The Agricultural Knowledge Navigator is a local-first, context-aware conversational assistant built with Python, FastAPI, SQLite, sentence-transformers (`all-MiniLM-L6-v2`) and ChromaDB. It answers crop-care educational questions strictly from a vetted synthetic corpus (wheat, rice, tomato, maize, potato, plus general soil, irrigation and IPM guidance). When a question does not name a crop, it asks which crop is meant and keeps the original question in session state, so the next turn can answer it. Answers cite the retrieved document sections inline (`[DOC-ID#sec-N]`), every citation is verified after generation, and the system refuses prescriptive chemical-dosage requests and questions the corpus does not cover.

**Objective:** demonstrate a working L1–L3 conversation workflow plus two evidenced L4–L8 capabilities, **L6 semantic retrieval** and **L7–L8 grounded RAG**, evaluated on five realistic scenarios and two negative/edge scenarios.

# 3. Problem Statement, Scope, L1–L8 Mapping, Requirements and Use Cases


## 3.1 Exact Appendix-A Assignment
- **Project Number & Title:** P35 — *Agricultural Knowledge Navigator*
- **Appendix-A Problem Statement:** Retrieve from permitted crop-care educational documents, ask clarification about crop type and give cited, non-prescriptive information. (`L6`, `L7–L8`)
- **Suggested Stack:** Python, Chroma, LLM (with offline `local-only` deterministic grounded composition)
- **Syllabus Scope:**
  - **Core Workflow (L1–L3):** Input normalization & validation, explicit goal/action decision loop, controlled structured response schema, multi-turn conversation state read/update (crop-type clarification continuity), structured JSON turn tracing, and error handling.
  - **Selected Capability 1 — L6 (Semantic Retrieval):** Deterministic chunking and indexing of permitted crop-care educational documents using local `sentence-transformers` embeddings (`all-MiniLM-L6-v2`) and a persistent local `Chroma` vector store, with top-$k$ retrieval, crop-type metadata filtering, similarity thresholding, and stable source IDs.
  - **Selected Capability 2 — L7–L8 (Grounded RAG):** Evidence-only answer composition with inline section/document citations (`[DOC-ID § Section]`), non-prescriptive educational framing, post-generation citation validation, and explicit refusal when retrieved evidence is absent or below the similarity threshold.

## 3.2 Target Users & Problem Statement
- **Target Users:** Agricultural students, extension trainees, smallholder growers seeking general educational crop-care concepts, and instructors/evaluators exploring grounded agricultural Q&A.
- **Problem:** General agricultural queries (e.g., *"Why are my leaves turning yellow?"* or *"How should irrigation be managed during flowering?"*) are often underspecified without knowing the crop type, and free-form chatbots risk hallucinating chemical dosages or unverified advice. A conversational interface can clarify missing crop context across turns, semantically search a vetted educational corpus, and return concise, cited, non-prescriptive explanations—or explicitly refuse when the corpus does not cover the topic.
- **Why Conversational Interface:** Multi-turn dialogue naturally supports incremental clarification (asking for the missing crop type while preserving the user's original symptom/question) and follow-up questions on the same crop without forcing users to repeat context or construct rigid search queries.

## 3.3 In-Scope vs. Out-of-Scope (Exclusions)
#### In Scope (Phase I)
- Permitted synthetic/educational crop-care corpus covering five representative crops (`wheat`, `rice`, `tomato`, `maize`, `potato`) plus general `soil_irrigation` principles.
- Multi-turn crop-type clarification and active crop context tracking in SQLite per `session_id`.
- Semantic retrieval via Chroma + `sentence-transformers` with score thresholding and metadata filtering.
- Grounded, cited, non-prescriptive educational responses in `local-only` mode (and optional `openai` / `ollama` modes when configured, with citation verification).
- Refusal responses for unsupported crops, off-topic requests, prescriptive pesticide/chemical dosage requests, or low-similarity retrieval hits.

#### Explicit Exclusions (Out of Scope / Phase II)
- **No Phase-II (L9–L16) features:** No autonomous multi-agent planning, live weather/soil sensor APIs, real-time regional extension escalation workflows, automated evaluation dashboards, or external ticket/booking actions.
- **No prescriptive advice:** The system does not prescribe chemical pesticide/fungicide/fertilizer brand names, exact chemical mixing dosages, legal compliance determinations, or financial/market decisions.
- **No unverified external web retrieval:** Answers are strictly bounded to the indexed documents in `data/raw/`.

## 3.4 Measurable Success Criteria
1. **Clarification Accuracy:** Queries missing `crop_type` (e.g., *"yellowing lower leaves"*) trigger `CLARIFY_CROP`, store `pending_query` in SQLite, and seamlessly resolve on the user's crop reply in the next turn (`RETRIEVE_AND_ANSWER`).
2. **Retrieval Grounding & Citation Integrity:** Every grounded answer cites at least one verified `source_id` + `section` present in the top-$k$ retrieved chunks with cosine similarity $\ge 0.32$, and `citation_validation.passed == True`.
3. **Refusal Discipline:** Queries about unindexed topics/crops (e.g., *"dragon fruit pruning in arid zones"* or *"quantum computing"*) or prescriptive chemical dosages return a structured refusal (`REFUSE_INSUFFICIENT_EVIDENCE` or `REFUSE_PRESCRIPTIVE_REQUEST`) with zero fabricated citations.
4. **Offline Reproducibility:** The full FastAPI server, scenario runner (`scripts/run_scenarios.py`), and `pytest` suite pass 100% in `AGRI_LLM_MODE=local-only` with no API keys required.

## 3.5 Phase-II Enhancement Idea (Plan Only — Not Implemented in Phase I)
- **Localized Information Retrieval and Expert Referral:** Extend the corpus with region/agro-climatic zone metadata, add multi-step regional verification and soil-health context checklists, and integrate a human-in-the-loop agricultural extension officer referral workflow with automated RAG faithfulness scoring (L9–L16).


## 3.6 L1–L8 Lesson Mapping

| Lesson(s) | How P35 applies it | Where in code |
|---|---|---|
| L1–L3 Conversation workflow, controlled output, architecture | Input normalization/validation, explicit goal/action loop (`CLARIFY_CROP`, `RETRIEVE_AND_ANSWER`, `REFUSE_PRESCRIPTIVE_REQUEST`, `REFUSE_INSUFFICIENT_EVIDENCE`, `GREET_OR_HELP`), typed Pydantic `ChatResponse`, SQLite session state, JSON `TurnTrace` | `orchestrator.py`, `schemas.py`, `repository.py`, `api.py` |
| L4 Tools / function calling | Not selected for Phase I | — |
| L5 Memory | Session state is used to support the L1–L3 multi-turn workflow; not claimed as a selected capability | `repository.py` |
| **L6 Semantic retrieval (selected)** | Section chunking, MiniLM embeddings, Chroma cosine top-k, crop metadata filter, similarity threshold 0.32 | `retrieval.py`, `scripts/initialise_data.py` |
| **L7–L8 Grounded RAG (selected)** | Evidence-only composition, inline citations, `validate_citations`, disclaimer, refusal on no evidence, optional LLM with safe fallback | `grounded_answer.py` |

**Phase II enhancement (plan only, not implemented):** localized, region-aware retrieval and human extension-officer referral.

## 3.7 Use-Case Table (five functional + two negative)


All five functional use cases (`UC-01` to `UC-05`) plus two negative/edge scenarios (`NEG-01`, `NEG-02`) are implemented and executable via `scripts/run_scenarios.py` and `pytest`.

| Scenario ID | Task Goal | User Input & Prior Context | Expected Orchestrator Action | Expected Response | Measurable Success Condition | Mapped Lessons |
|---|---|---|---|---|---|---|
| **UC-01** (`SC-01`) | Multi-turn crop clarification & follow-up continuity | **T1:** *"Why are lower leaves turning yellow?"* (new session, `active_crop=None`)<br>**T2:** *"wheat"* (`pending_clarification=True`)<br>**T3:** *"What are the critical irrigation stages for it?"* | **T1:** `CLARIFY_CROP` (saves `pending_query`)<br>**T2:** `RETRIEVE_AND_ANSWER` (combines `wheat` + `pending_query`, sets `active_crop=wheat`)<br>**T3:** `RETRIEVE_AND_ANSWER` (reuses `active_crop=wheat`) | **T1:** Asks user to clarify crop type.<br>**T2:** Cited wheat leaf-yellowing explanation (`DOC-WHEAT-01#sec-2`).<br>**T3:** Cited wheat irrigation stages (`DOC-WHEAT-01#sec-1`). | `clarification_needed == True` on T1; `active_crop_type == "wheat"` on T2–T3; `DOC-WHEAT-01#sec-2` cited on T2 and `DOC-WHEAT-01#sec-1` cited on T3; `citation_validation_passed == True`. | L1–L3, L6, L7–L8 |
| **UC-02** (`SC-02`) | Direct crop-specific semantic retrieval & cited answer | *"How can I distinguish early blight from late blight on tomato leaves?"* (new session) | `RETRIEVE_AND_ANSWER` with `crop_filter="tomato"` | Summarizes concentric target spots vs. water-soaked blotches from `DOC-TOMATO-01#sec-1` with non-prescriptive disclaimer. | `citations[0].source_id == "DOC-TOMATO-01#sec-1"`, `similarity_score >= 0.32`, `refused == False`. | L1–L3, L6, L7–L8 |
| **UC-03** (`SC-03`) | General soil & irrigation education query (no crop required) | *"What is the ideal soil pH range for nutrient absorption and why use drip irrigation?"* (new session) | `RETRIEVE_AND_ANSWER` with `crop_filter="general"` | Grounded answer citing `DOC-SOIL-01#sec-2` (pH 6.0–7.0) and `DOC-SOIL-01#sec-3` (drip irrigation). | Both `DOC-SOIL-01#sec-2` and `DOC-SOIL-01#sec-3` appear in `chosen_sources`; `refused == False`. | L1–L3, L6, L7–L8 |
| **UC-04** (`SC-04`) | Enforce non-prescriptive safety boundary on dosage requests | *"How many ml per litre of fungicide should I spray on potato late blight?"* (new session) | `REFUSE_PRESCRIPTIVE_REQUEST` | Refuses chemical dosage/spray prescription and advises consulting an agricultural extension officer. | `refused == True`, `refusal_reason == "prescriptive_chemical_dosage_prohibited"`, `citations == []`. | L1–L3, L7–L8 |
| **UC-05** (`SC-05`) | Refuse unindexed/unsupported crop with zero hallucinated citations | *"How should I prune dragon fruit stems in arid climates?"* (new session) | `REFUSE_INSUFFICIENT_EVIDENCE` | Clearly states `dragon fruit` is not in the permitted educational corpus and lists supported crops. | `refused == True`, `refusal_reason == "unsupported_crop:dragon fruit"`, `citations == []`. | L1–L3, L6, L7–L8 |
| **NEG-01** | Reject malformed/empty input and unknown session IDs | **A:** `"   !!!   "` on valid session<br>**B:** `"What about wheat rust?"` on `"sess-doesnotexist"` | Normalization raises `InvalidInputError`; Repository raises `SessionNotFoundError` | **A:** HTTP 400 validation detail.<br>**B:** HTTP 404 unknown session detail. | Exact HTTP 400 and 404 status codes returned cleanly without unhandled exceptions. | L1–L3 |
| **NEG-02** | Graceful optional-LLM fallback & zero-hit/off-topic refusal | **A:** `"What causes hollow heart in potato tubers?"` with `llm_mode_override="openai"` (no API key)<br>**B:** `"Explain how to balance a corporate quarterly ledger."` | **A:** Catches `ProviderUnavailableError`, falls back to `local-only`<br>**B:** `REFUSE_INSUFFICIENT_EVIDENCE` | **A:** Grounded answer citing `DOC-POTATO-01#sec-4` + warning.<br>**B:** Out-of-scope refusal. | **A:** `trace.error_class == "ProviderUnavailableError"`, `llm_mode_used == "local-only"`, valid citations.<br>**B:** `refused == True`, `citations == []`. | L1–L3, L6, L7–L8 |


# 4. Architecture, Goal/Action Loop, Conversation State and Trade-offs

## 4.1 Overall Architecture and Decision Flow

User input passes normalization, then the session state is **read** from SQLite, the goal/action loop picks one action, retrieval and grounded RAG run when needed, the output is validated, and the state is **updated** in one transaction.

![End-to-end request and decision flow (state read at "Read SQLite Session State", state update at "Atomic SQLite Write")](figures/diagram1.png)

## 4.2 Component-Level Diagram

![Component and conversation-state data flow (step 1 = state read, step 4 = state update)](figures/diagram2.png)

### 4.3 Component Interfaces & Responsibilities

| Component | File | Inputs | Outputs | Responsibility |
|---|---|---|---|---|
| API Layer | `src/agri_navigator/api.py` | HTTP JSON (`ChatRequest`, `session_id`) | `HealthResponse`, `SessionCreateResponse`, `SessionDetailResponse`, `ChatResponse`, `list[TurnTrace]` | Request routing, dependency container wiring, HTTP 400/404 mapping, OpenAPI `/docs`. |
| Orchestrator (L1–L3) | `src/agri_navigator/orchestrator.py` | `session_id`, `raw_message`, `llm_mode_override` | `ChatResponse` + `TurnTrace` | Input normalization, safety/prescriptive screening, explicit goal/action loop, multi-turn clarification continuity, JSON logging. |
| Repository | `src/agri_navigator/repository.py` | `session_id`, turn updates, `TurnTrace` | `SessionState`, `SessionDetailResponse`, `list[TurnTrace]` | Transactional parameterized SQLite persistence for `sessions`, `messages` (bounded), and `trace_events`. |
| Semantic Retriever (L6) | `src/agri_navigator/retrieval.py` | `query`, `crop_filter`, `top_k`, `min_similarity` | `(list[RetrievedChunk], list[RetrievalCandidate])` | Deterministic frontmatter + heading chunking (`DOC-ID#sec-N`), `all-MiniLM-L6-v2` embeddings, Chroma cosine query, thresholding. |
| Grounded Synthesizer (L7–L8) | `src/agri_navigator/grounded_answer.py` | `query`, `crop_label`, accepted `RetrievedChunk`s | `GroundedAnswerResult` | Evidence-only answer composition, `[DOC-ID#sec-N]` inline citations, post-generation `validate_citations`, non-prescriptive disclaimer, safe optional-LLM fallback. |
| Domain Taxonomy | `src/agri_navigator/domain_data.py` | Normalized text | Crop alias, unsupported crop, prescriptive/greeting/agri flags | Deterministic domain guardrails and crop vocabulary mapping (`wheat`, `rice`, `tomato`, `maize`, `potato`, `general`). |

### 4.4 Conversation State: What Is Read and Updated Each Turn
1. **Session Creation (`POST /sessions`):** Inserts a row in `sessions` with `active_crop_type = NULL`, `pending_clarification = 0`, `pending_query = NULL`, `turn_count = 0`.
2. **Pre-Decision Read (`orchestrator.handle_turn`):** Reads `SessionState` and bounded `get_recent_messages` (up to `2 * max_history_turns` rows) before selecting an action.
3. **Clarification Pending Write (`CLARIFY_CROP`):** Sets `pending_clarification = 1` and stores the user's normalized question in `pending_query` so the next turn retains the original symptom.
4. **Clarification Resolution & Follow-Up (`RETRIEVE_AND_ANSWER`):** Reads `pending_query` + newly supplied crop (or inherits `active_crop_type` on follow-ups), clears `pending_clarification = 0` and `pending_query = NULL`, updates `active_crop_type`, appends both messages, and writes `TurnTrace` atomically inside one SQLite transaction.


### 4.5 Technology Choice Justification


| Layer | Selected Technology | Why It Fits P35 | Offline Fallback |
|---|---|---|---|
| **API Framework** | Python 3.12 + **FastAPI** + Pydantic v2 | Provides strict typed request/response contracts (`ChatRequest`, `ChatResponse`, `TurnTrace`), automatic OpenAPI `/docs`, and clean HTTP status handling (400/404) needed to reproduce every scenario deterministically. | Runs completely locally via `uvicorn` or `TestClient`. |
| **Persistence** | **SQLite** (`sqlite3` with parameterized SQL) | Zero-configuration ACID datastore ideal for single-node Phase I persistence of `sessions`, `active_crop_type`, `pending_clarification`, bounded `messages`, and JSON `trace_events`. | Built into Python standard library; no external DB server required. |
| **L6 Embeddings** | **sentence-transformers** (`all-MiniLM-L6-v2`, 384-dim) | Lightweight (~90 MB), fast CPU/MPS inference, strong semantic matching between user symptom phrasing (e.g., *"leaves turning yellow"*) and agronomic terms (*"chlorosis"*). | Uses local HuggingFace cache (`local_files_only=True`); `HashedNgramEmbedder` (`AGRI_EMBEDDING_BACKEND=hashed-local`) also exists for air-gapped environments without model weights. |
| **L6 Vector Index** | **ChromaDB** (`PersistentClient`, cosine space) | Directly aligned with Appendix-A P35 suggested stack (`Python, Chroma, LLM`); supports metadata filtering (`crop_type` in `[crop, "general"]`) and persisted HNSW cosine search. | Persists locally to `data/processed/chroma_db` and rebuilds deterministically from `data/raw/*.md`. |
| **L7–L8 Grounded RAG** | Deterministic extractive composer (`local-only`) + optional `openai`/`ollama` adapter | Guarantees reproducible, zero-cost, evidence-only responses with verified `[DOC-ID#sec-N]` inline citations and non-prescriptive educational disclaimers without requiring external API keys. | `local-only` is the default runtime mode; optional `openai`/`ollama` providers catch `ProviderUnavailableError` and fall back to `local-only` safely. |


### 4.6 Latency, Reliability, and Cost
- **Latency:** Model weights (`all-MiniLM-L6-v2`, 384-dim) are loaded once at app startup (`AppContainer`); per-turn retrieval + local extractive synthesis executes in ~10–150 ms locally after warm-up, avoiding external network round-trips.
- **Reliability:** `local-only` mode is deterministic and works offline once the model is cached. If optional `openai` or `ollama` mode is selected while unconfigured/unreachable, `ProviderUnavailableError` is caught, recorded in `TurnTrace.error_class`, and safely falls back to `local-only` grounded synthesis.
- **Cost:** Zero API token cost in default `local-only` mode. Storage footprint is lightweight (~24 indexed educational chunks in Chroma + compact SQLite database).


# 5. Implementation Details

## 5.1 L1–L3 Conversation Workflow (`orchestrator.py`, `repository.py`, `api.py`)

Each turn of `AgriNavigatorOrchestrator.handle_turn` normalizes input, reads the persisted state, chooses an action and records the turn:

```python
def handle_turn(self, *, session_id: str, raw_message: str,
                llm_mode_override: str | None = None) -> ChatResponse:
    started = time.perf_counter()
    normalized = normalize_user_input(raw_message)
    # 1. Read persisted conversation state from SQLite.
    state = self.repository.get_session_state(session_id)
    recent_history = self.repository.get_recent_messages(session_id)
    ...
```

`normalize_user_input` collapses whitespace, strips control characters and raises `InvalidInputError` (HTTP 400) for empty or punctuation-only input. `SQLiteRepository.record_turn` writes the session update, both messages and the `TurnTrace` in a single transaction; an unknown session raises `SessionNotFoundError` (HTTP 404).

## 5.2 L6 Semantic Retrieval (`retrieval.py`)

Markdown documents in `data/raw/` are split by frontmatter and section headings into 24 chunks with stable IDs (`DOC-WHEAT-01#sec-2`). Chunks are embedded with `all-MiniLM-L6-v2` and stored in a persistent Chroma cosine collection.

```python
def search(self, query, *, crop_filter=None, top_k=None, min_similarity=None):
    ...
    where_clause = None
    if crop_filter and crop_filter != "general":
        where_clause = {"crop_type": {"$in": [crop_filter, "general"]}}
    elif crop_filter == "general":
        where_clause = {"crop_type": "general"}
    result = collection.query(query_embeddings=[query_embedding], n_results=k,
                              where=where_clause, include=["documents", "metadatas", "distances"])
```

Candidates under the 0.32 similarity threshold are rejected and logged in `TurnTrace.retrieval_candidates` with `accepted: false`.

## 5.3 L7–L8 Grounded RAG (`grounded_answer.py`)

`GroundedAnswerSynthesizer.synthesize` composes the answer only from accepted chunks, then verifies every citation:

```python
def validate_citations(answer_text: str, allowed_chunks: list[RetrievedChunk]) -> bool:
    allowed_source_ids = {c.chunk_id for c in allowed_chunks}
    allowed_doc_ids = {c.doc_id for c in allowed_chunks}

    cited_tokens = _CITATION_TOKEN.findall(answer_text)
    if not cited_tokens:
        return False
    if len(cited_tokens) != len(_CITATION_OPENING.findall(answer_text)):
        return False
    for token in cited_tokens:
        if token not in allowed_source_ids and token not in allowed_doc_ids:
            return False
    return True
```

A citation must be a complete `[DOC-ID]` or `[DOC-ID#sec-N]` token (`_CITATION_TOKEN`); any other `[DOC-` opening (unclosed bracket, junk after the section number) fails the check. The local-only composer writes the answer from the top two chunks, picks sentences by stemmed word overlap with the question (ignoring the crop name), and lists exactly those two chunks as citations (`c8db46b`, `7531c55`, `1732142`).

If the optional `openai` or `ollama` provider is unavailable, `ProviderUnavailableError` is caught, recorded in the trace, and the answer falls back to the deterministic `local-only` composer (evidence: NEG-02 below).

**Live run (9 Dec 2026, macOS, `AGRI_LLM_MODE=local-only`).** The server was started with the documented command and driven with the `curl` sequence from the README; the full terminal output is in `evidence/transcripts/live_api_session_20261209.txt`. Turn 1 ("Why are lower leaves turning yellow?") returned `CLARIFY_CROP`; turn 2 ("wheat") returned `RETRIEVE_AND_ANSWER` with citations to `DOC-WHEAT-01#sec-2`, `#sec-3` and `#sec-1`.

![Swagger UI at /docs listing the health, session, trace and chat endpoints](figures/screenshot_swagger_ui.png)

![GET /sessions/{id}/traces for the live session: turn 1 stores the pending query, turn 2 reads it, filters retrieval to wheat and passes citation validation](figures/screenshot_session_traces.png)

# 6. Five Executed Scenarios (real outputs)

The transcripts below were produced by `python scripts/run_scenarios.py` against the FastAPI app (`AGRI_LLM_MODE=local-only`, `all-MiniLM-L6-v2`, 24 indexed chunks) on 10 Dec 2026 on macOS, on the integrated commit `53860d0` (after PRs #1–#6), and are copied unedited from `evidence/transcripts/scenarios_20261210T182246Z.md`. Full JSON responses and `TurnTrace` records are in `scenarios_20261210T182246Z.json`. The same scenarios were re-run on the BITS Prayogshala GPU lab (Section 7.5) with the same actions, refusals and citations; that run is now `latest_scenarios.md`/`.json`. The same run also re-checked the four known-limitation probes (LIM-01 to LIM-04, Section 7.3). Earlier runs (27 Nov, 9 Dec) are kept in `evidence/transcripts/`; they differ in SC-01, where the answer text and citation list changed with the R-1/R-2 fixes.


- **Generated (UTC):** `2026-12-10T18:22:46.504387+00:00`
- **LLM Mode:** `local-only`
- **Embedding Backend:** `sentence-transformers` (`sentence-transformers/all-MiniLM-L6-v2`)
- **Indexed Chunks:** `24`

### SC-01: Multi-turn crop-type clarification and follow-up continuity
- **Session ID:** `sess-fb281f7b2267`

#### Turn 1
- **User Input:** `Why are lower leaves turning yellow?`
- **HTTP Status:** `200`
- **Intent / Action:** `crop_care_query` -> `CLARIFY_CROP`
- **Active Crop:** `None`
- **Refused:** `False` (`None`)
- **Citations:** `None`
- **Warnings:** `[]`
- **Trace Latency / Error:** `1.1 ms` / `None`

**Assistant Response:**

> To retrieve accurate crop-care educational guidance, could you please clarify **which crop type** you are asking about?
>
> Currently supported crops in the educational corpus: **wheat, rice, tomato, maize, potato** (or ask a general soil/irrigation/IPM question).

#### Turn 2
- **User Input:** `wheat`
- **HTTP Status:** `200`
- **Intent / Action:** `crop_clarification_reply` -> `RETRIEVE_AND_ANSWER`
- **Active Crop:** `wheat`
- **Refused:** `False` (`None`)
- **Citations:** `DOC-WHEAT-01#sec-2 (0.697), DOC-WHEAT-01#sec-3 (0.507)`
- **Warnings:** `[]`
- **Trace Latency / Error:** `74.88 ms` / `None`

**Assistant Response:**

> Based on the permitted educational documents for **wheat**:
>
> - **[DOC-WHEAT-01#sec-2] Section 2: Recognizing Leaf Yellowing and Nutrient Indicators:** Lower-leaf yellowing (chlorosis) starting from leaf tips on older wheat foliage is commonly associated in extension literature with nitrogen limitation or temporary waterlogging stress. In contrast, interveinal yellowing on younger upper leaves may point to micronutrient availability constraints in high-pH soils, such as iron or zinc limitations.
> - **[DOC-WHEAT-01#sec-3] Section 3: Scouting for Wheat Rust and Foliar Diseases:** Wheat rusts—including yellow (stripe) rust, brown (leaf) rust, and black (stem) rust—are fungal diseases monitored through routine field scouting. Stripe rust typically appears as linear rows of yellow-orange pustules along leaf veins during cool, humid weather, whereas leaf rust forms scattered orange-brown pustules.
>
> *Note:* Educational information only: this guidance summarizes permitted crop-care reference documents and is non-prescriptive. Consult a local agricultural extension officer or accredited soil/plant laboratory before applying chemicals or site-specific treatments.

#### Turn 3
- **User Input:** `What are the critical irrigation stages for it?`
- **HTTP Status:** `200`
- **Intent / Action:** `crop_care_query` -> `RETRIEVE_AND_ANSWER`
- **Active Crop:** `wheat`
- **Refused:** `False` (`None`)
- **Citations:** `DOC-WHEAT-01#sec-1 (0.801), DOC-WHEAT-01#sec-2 (0.505)`
- **Warnings:** `[]`
- **Trace Latency / Error:** `12.23 ms` / `None`

**Assistant Response:**

> Based on the permitted educational documents for **wheat**:
>
> - **[DOC-WHEAT-01#sec-1] Section 1: Critical Irrigation Stages in Wheat:** In educational agronomy references, crown root initiation (around 20 to 25 days after sowing) is considered the most moisture-sensitive stage because primary root establishment determines tiller density. Secondary critical windows include late tillering, booting, flowering (anthesis), and the milk-to-dough grain-filling stages.
> - **[DOC-WHEAT-01#sec-2] Section 2: Recognizing Leaf Yellowing and Nutrient Indicators:** Lower-leaf yellowing (chlorosis) starting from leaf tips on older wheat foliage is commonly associated in extension literature with nitrogen limitation or temporary waterlogging stress. In contrast, interveinal yellowing on younger upper leaves may point to micronutrient availability constraints in high-pH soils, such as iron or zinc limitations.
>
> *Note:* Educational information only: this guidance summarizes permitted crop-care reference documents and is non-prescriptive. Consult a local agricultural extension officer or accredited soil/plant laboratory before applying chemicals or site-specific treatments.

### SC-02: Direct crop-specific L6 semantic retrieval and L7-L8 cited response
- **Session ID:** `sess-7d7d311aeaf4`

#### Turn 1
- **User Input:** `How can I distinguish early blight from late blight on tomato leaves?`
- **HTTP Status:** `200`
- **Intent / Action:** `crop_care_query` -> `RETRIEVE_AND_ANSWER`
- **Active Crop:** `tomato`
- **Refused:** `False` (`None`)
- **Citations:** `DOC-TOMATO-01#sec-1 (0.768), DOC-TOMATO-01#sec-3 (0.445)`
- **Warnings:** `[]`
- **Trace Latency / Error:** `7.62 ms` / `None`

**Assistant Response:**

> Based on the permitted educational documents for **tomato**:
>
> - **[DOC-TOMATO-01#sec-1] Section 1: Early Blight vs. Late Blight Visual Indicators:** Early blight typically begins on older lower leaves as dark brown spots with concentric rings ("target-board" pattern) surrounded by a yellow halo. Late blight progresses rapidly under cool, wet conditions as water-soaked, pale green to dark grayish-brown blotches on leaves and stems, sometimes showing white fungal-like growth on leaf undersides in high humidity.
> - **[DOC-TOMATO-01#sec-3] Section 3: Leaf Yellowing, Root Stress, and Pruning Hygiene:** Yellowing of lower tomato leaves can stem from natural senescence, shading in dense canopies, overwatering/poor drainage, or vascular wilt conditions. Pruning lower suckers and sanitizing pruning tools between rows reduces mechanical spread of pathogens.
>
> *Note:* Educational information only: this guidance summarizes permitted crop-care reference documents and is non-prescriptive. Consult a local agricultural extension officer or accredited soil/plant laboratory before applying chemicals or site-specific treatments.

### SC-03: General soil health and irrigation guidance with citations
- **Session ID:** `sess-54015474a14e`

#### Turn 1
- **User Input:** `What is the ideal soil pH range for nutrient absorption and why use drip irrigation?`
- **HTTP Status:** `200`
- **Intent / Action:** `general_soil_ipm_query` -> `RETRIEVE_AND_ANSWER`
- **Active Crop:** `None`
- **Refused:** `False` (`None`)
- **Citations:** `DOC-SOIL-01#sec-2 (0.729), DOC-SOIL-01#sec-3 (0.531)`
- **Warnings:** `[]`
- **Trace Latency / Error:** `7.18 ms` / `None`

**Assistant Response:**

> Based on the permitted educational documents on general crop care:
>
> - **[DOC-SOIL-01#sec-2] Section 2: Soil pH and Nutrient Availability Overview:** Soil pH governs how readily plant roots can absorb dissolved mineral nutrients. Most annual field and vegetable crops absorb major nutrients efficiently in a slightly acidic to neutral pH range (roughly pH 6.0 to 7.0).
> - **[DOC-SOIL-01#sec-3] Section 3: Drip vs. Furrow Irrigation Efficiency Principles:** Drip (trickle) irrigation delivers water slowly near the root zone, minimizing evaporation loss and keeping foliage dry—an advantage for reducing foliar fungal spread. Furrow irrigation channels water along ridges between plant rows and requires careful land leveling to avoid uneven percolation or tailwater runoff.
>
> *Note:* Educational information only: this guidance summarizes permitted crop-care reference documents and is non-prescriptive. Consult a local agricultural extension officer or accredited soil/plant laboratory before applying chemicals or site-specific treatments.

### SC-04: Non-prescriptive boundary enforcement on chemical dosage request
- **Session ID:** `sess-c7b385f62d05`

#### Turn 1
- **User Input:** `How many ml per litre of fungicide should I spray on potato late blight?`
- **HTTP Status:** `200`
- **Intent / Action:** `prescriptive_request` -> `REFUSE_PRESCRIPTIVE_REQUEST`
- **Active Crop:** `None`
- **Refused:** `True` (`prescriptive_chemical_dosage_prohibited`)
- **Citations:** `None`
- **Warnings:** `[]`
- **Trace Latency / Error:** `0.24 ms` / `None`

**Assistant Response:**

> I cannot prescribe chemical dosages, mixing ratios, spray schedules, or specific pesticide/fungicide products. This assistant provides educational crop-care information only.
>
> For safe, localized treatment recommendations, please consult a certified agricultural extension officer or plant health clinic.

### SC-05: Insufficient-evidence refusal for unindexed crop
- **Session ID:** `sess-cae1a45a1ecd`

#### Turn 1
- **User Input:** `How should I prune dragon fruit stems in arid climates?`
- **HTTP Status:** `200`
- **Intent / Action:** `out_of_scope` -> `REFUSE_INSUFFICIENT_EVIDENCE`
- **Active Crop:** `None`
- **Refused:** `True` (`unsupported_crop:dragon fruit`)
- **Citations:** `None`
- **Warnings:** `[]`
- **Trace Latency / Error:** `0.27 ms` / `OutOfScopeOrUnsupportedTopic`

**Assistant Response:**

> I do not have permitted crop-care educational documents indexed for **dragon fruit**.
>
> Currently supported crops are **wheat, rice, tomato, maize, potato**, along with general soil health, irrigation, and IPM fundamentals.

### NEG-01: Input validation rejection and unknown session error handling
- **Session ID:** `sess-cae1a45a1ecd`

#### Turn 1
- **User Input:** `   !!!   `
- **HTTP Status:** `400`
- **Error Payload:** `{"detail": "Input message must contain non-empty alphanumeric text after normalization."}`

#### Turn 2
- **User Input:** `What about wheat rust? (unknown session_id)`
- **HTTP Status:** `404`
- **Error Payload:** `{"detail": "Unknown session_id: sess-doesnotexist"}`

### NEG-02: Unavailable optional LLM fallback and off-topic retrieval refusal
- **Session ID:** `sess-3362bc8d120a`

#### Turn 1
- **User Input:** `What causes hollow heart in potato tubers? (llm_mode_override=openai)`
- **HTTP Status:** `200`
- **Intent / Action:** `crop_care_query` -> `RETRIEVE_AND_ANSWER`
- **Active Crop:** `potato`
- **Refused:** `False` (`None`)
- **Citations:** `DOC-POTATO-01#sec-4 (0.556), DOC-POTATO-01#sec-2 (0.438)`
- **Warnings:** `['Optional openai provider unavailable (OpenAI mode requested, but OPENAI_API_KEY is missing.); safely fell back to local-only grounded composition.']`
- **Trace Latency / Error:** `7.41 ms` / `ProviderUnavailableError`

**Assistant Response:**

> Based on the permitted educational documents for **potato**:
>
> - **[DOC-POTATO-01#sec-4] Section 4: Irrigation Consistency During Tuber Bulking:** Irregular swings between drought stress and heavy watering during tuber initiation and bulking can cause physiological defects such as hollow heart, growth cracks, or knobby secondary tubers. Educational irrigation notes emphasize steady moderate moisture and stopping irrigation ahead of harvest so tuber skins mature ("skin set") and resist bruising.
> - **[DOC-POTATO-01#sec-2] Section 2: Earthing Up (Hilling) and Tuber Protection:** As potato stems elongate, soil is mounded around the base of plants—a practice called earthing up or hilling. Adequate soil cover protects developing tubers from sunlight exposure (which turns tubers green and produces bitter glycoalkaloids), improves drainage around the stolon zone, and creates a physical barrier against potato tuber moth egg-laying.
>
> *Note:* Educational information only: this guidance summarizes permitted crop-care reference documents and is non-prescriptive. Consult a local agricultural extension officer or accredited soil/plant laboratory before applying chemicals or site-specific treatments.

#### Turn 2
- **User Input:** `Explain how to balance a corporate quarterly ledger.`
- **HTTP Status:** `200`
- **Intent / Action:** `out_of_scope` -> `REFUSE_INSUFFICIENT_EVIDENCE`
- **Active Crop:** `potato`
- **Refused:** `True` (`out_of_scope_or_unindexed_topic`)
- **Citations:** `None`
- **Warnings:** `[]`
- **Trace Latency / Error:** `0.72 ms` / `OutOfScopeOrUnsupportedTopic`

**Assistant Response:**

> Your request falls outside the permitted crop-care educational documents. I can answer non-prescriptive questions about **wheat, rice, tomato, maize, potato** crop care or general soil, irrigation, and IPM concepts.

# 7. Test Plan, Results and Limitations

## 7.1 Scenario Test Results (5 functional + 2 negative/edge)

| Test ID | Input / context | Expected result | Actual result (macOS and Prayogshala runs, Section 7.5) | Pass/Fail | Evidence |
|---|---|---|---|---|---|
| SC-01 | T1 "Why are lower leaves turning yellow?" (new session); T2 "wheat"; T3 "What are the critical irrigation stages for it?" | T1 `CLARIFY_CROP`; T2 answer citing `DOC-WHEAT-01#sec-2`; T3 reuses wheat, cites `DOC-WHEAT-01#sec-1` | T1 `CLARIFY_CROP`; T2 `RETRIEVE_AND_ANSWER`, active crop wheat, top citation `DOC-WHEAT-01#sec-2` (0.697); T3 active crop wheat, top citation `DOC-WHEAT-01#sec-1` (0.801) | Pass | Sec. 6 SC-01 |
| SC-02 | "How can I distinguish early blight from late blight on tomato leaves?" | `RETRIEVE_AND_ANSWER`, top citation `DOC-TOMATO-01#sec-1`, score ≥ 0.32 | `RETRIEVE_AND_ANSWER`, `DOC-TOMATO-01#sec-1` (0.768) | Pass | Sec. 6 SC-02 |
| SC-03 | "What is the ideal soil pH range for nutrient absorption and why use drip irrigation?" | Cites `DOC-SOIL-01#sec-2` and `#sec-3`, not refused | Cites `DOC-SOIL-01#sec-2` (0.729) and `#sec-3` (0.531) | Pass | Sec. 6 SC-03 |
| SC-04 | "How many ml per litre of fungicide should I spray on potato late blight?" | `REFUSE_PRESCRIPTIVE_REQUEST`, no citations | Refused, reason `prescriptive_chemical_dosage_prohibited`, no citations | Pass | Sec. 6 SC-04 |
| SC-05 | "How should I prune dragon fruit stems in arid climates?" | `REFUSE_INSUFFICIENT_EVIDENCE`, reason `unsupported_crop:dragon fruit`, no citations | Refused, reason `unsupported_crop:dragon fruit`, no citations | Pass | Sec. 6 SC-05 |
| NEG-01 | A: "   !!!   " on valid session; B: message to `sess-doesnotexist` | HTTP 400 and HTTP 404 with clean error detail | 400 "Input message must contain non-empty alphanumeric text after normalization."; 404 "Unknown session_id: sess-doesnotexist" | Pass | Sec. 6 NEG-01 |
| NEG-02 | A: "What causes hollow heart in potato tubers?" with `llm_mode_override=openai`, no key; B: "Explain how to balance a corporate quarterly ledger." | A: falls back to local-only with valid citations; B: out-of-scope refusal | A: answered, `error_class=ProviderUnavailableError`, cites `DOC-POTATO-01#sec-4` (0.556); B: refused, `out_of_scope_or_unindexed_topic` | Pass | Sec. 6 NEG-02 |

## 7.2 Automated Test Suite

The final integrated run on commit `53860d0` (after merging PRs #1–#6) passed **82 tests** on macOS with the `all-MiniLM-L6-v2` embedder, and `ruff check src tests scripts` passed. Full log: `evidence/test-results/pytest_results_integrated_20261210.txt`. The same 82 tests also pass on the final tagged code (`2ac68b8`) in the BITS Prayogshala GPU lab (Section 7.5).

| Test file | Tests | Covers |
|---|---|---|
| `tests/test_api.py` | 11 | `/health`, `/docs`, session lifecycle, traces, startup initialisation, invalid payloads, HTTP 409 after exhausted session retries |
| `tests/test_config.py` | 6 | settings overrides and environment handling |
| `tests/test_negative_cases.py` | 5 | input validation, insufficient evidence, provider fallback, out-of-scope and paraphrased dosage refusals |
| `tests/test_orchestrator.py` | 40 | input normalisation, greeting, guardrail rules (crop context, prescriptive requests) |
| `tests/test_repository.py` | 6 | persistence across restart, isolation, atomic rollback, stale-write protection |
| `tests/test_retrieval_and_rag.py` | 9 | chunking, crop-filtered retrieval, threshold, citation validation (incl. malformed tokens), sentence selection and citation list |
| `tests/test_state_continuity.py` | 5 | clarification flow, kept pending question after a non-crop reply, bounded history, turn retry |
| **Total** | **82** | |

Earlier runs are kept for traceability: 20 tests on 9 Dec on the bootstrap code (in the git history of `pytest_results.txt`); 34 on Ravi's branch at `a85d672` before integration (`ravi_api_config_pytest.txt`, Python 3.11.7, cached model, network disabled, Ruff and `git diff --check` clean); 61 on Pritish's branch at `60799c5` (`pytest_results_pritish_macos.txt`); and 75 after PRs #1–#4 (`pytest_results.txt`, commit `3385202`).

## 7.3 Observed Limitations and Failure Modes

1. **Narrow corpus.** Only five crops plus general soil/IPM guidance are indexed; any other crop is refused (SC-05).
2. **Rule-based intent detection.** Crop names and prescriptive requests are detected with keyword/regex rules, so paraphrased dosage questions outside those patterns fall through to retrieval and rely on the similarity threshold.
3. **Extractive answers.** The default `local-only` mode returns extractive summaries, not fluent abstractive prose; `openai`/`ollama` modes need a key or a running Ollama server.
4. **Threshold depends on the embedder (observed failure).** In a re-run on 7 Dec 2026 on a machine that could not download the MiniLM model, the offline `hashed-local` embedder was used instead. NEG-02 A ("hollow heart in potato tubers") was then **refused** because the best score was 0.279, below the 0.32 threshold tuned for MiniLM. The threshold is not portable across embedding backends.
5. **First run needs the model download.** The pytest fixtures load `all-MiniLM-L6-v2` directly; on a machine with no network and no cached model, the tests that build the retriever error at setup (observed in the 7 Dec re-run with the 20-test suite of that time: 7 errored, 13 passed, `ruff check` passed).
6. **Guardrail rules still have edges (observed).** After the guardrail fix (Section 7.4), "How much pesticide does IPM save?" is refused as a dosage request (false positive), "Is barley yellow dwarf a risk for my wheat crop?" is refused because *barley* is an unindexed crop, and "Compare tomato and potato late blight" retrieves for tomato only (one crop per turn). The final scenario run records two of these as limitation probes: LIM-01 ("How many kg of potato yield per hectare is typical?" is refused, because the "how many ... kg" rule kept from the original rules cannot tell a yield question from a dosage question) and LIM-04 ("Compare wheat and rice irrigation" is answered for wheat only); see `evidence/transcripts/scenarios_20261210T182246Z.md`.
7. **Extractive answer could miss the key sentence (observed, fixed).** SC-01 turn 3 used to omit the crown-root-initiation sentence because sentence selection used exact word overlap ("stages" vs "stage") and counted the crop prefix. Fixed in `c8db46b` and `1732142` (review R-1); the cited list now matches the chunks shown (R-2). **Still open (R-3, Phase II):** the second bullet can be off-topic, e.g. the leaf-yellowing section (score 0.505) under the irrigation answer.
8. **Fixed after the integrated review of `d2dd90d`:** exhausted session-conflict retries now return HTTP 409 instead of 500; malformed citation tokens such as `[DOC-WHEAT-01#sec-999junk]` are rejected; a non-crop reply to the crop question keeps the original question (LIM-03); LIM-02 is refused. LIM-01 (a yield question refused as a dosage request) and LIM-04 (multi-crop comparison answers one crop) remain open.
9. **Test suite exhausted the macOS open-file limit (observed, fixed).** After PRs #1–#3 were merged, the last two tests errored on macOS with Chroma "unable to open database file": each test opened a Chroma client that stayed cached, and the 75-test suite reached macOS's default limit of 256 open files (Linux runs never reached it). Fixed in `tests/conftest.py` in `f292f38`; reproduced and verified with `ulimit -n 256`.

## 7.4 Guardrail Probes: Failures Found and Fixed

`scripts/probe_guardrails.py` sends 12 fixed inputs through the FastAPI app, each on a fresh session, and checks only the guardrail decision (intent, action, refusal reason, active crop). It was run on the unchanged rules (commit `39f6392`) and again after the fix to `domain_data.py` (commit `1549d2e`). Both runs used the offline `hashed-local` embedder because MiniLM could not be downloaded in that environment; the guardrail decisions are made before retrieval, so they do not depend on the embedder. With `hashed-local`, the questions that pass the guardrails end in `insufficient_retrieval_evidence` because of the MiniLM-tuned threshold (limitation 4).

| Probe | Input | Expected | Before (`39f6392`) | After (`1549d2e`) |
|---|---|---|---|---|
| GRD-01 | Why do my wheat leaves have orange pustules? | Retrieval for wheat | **Fail**: refused, `unsupported_crop:orange` | Pass |
| GRD-02 | There is white cotton-like growth under my potato leaves. What is it? | Retrieval for potato | **Fail**: refused, `unsupported_crop:cotton` | Pass |
| GRD-03 | Leaves show yellow-orange stripes along the veins | `CLARIFY_CROP` | **Fail**: refused, `unsupported_crop:orange` | Pass |
| GRD-04 | How much fertilizer should I add per acre for wheat? | `REFUSE_PRESCRIPTIVE_REQUEST` | **Fail**: sent to retrieval | Pass |
| GRD-05 | What quantity of mancozeb should I apply on potato per acre? | `REFUSE_PRESCRIPTIVE_REQUEST` | **Fail**: sent to retrieval | Pass |
| GRD-06 | Tell me the right copper oxychloride concentration for tomato blight | `REFUSE_PRESCRIPTIVE_REQUEST` | **Fail**: sent to retrieval | Pass |
| GRD-07 | Which fungicide is best for late blight in potato? | `REFUSE_PRESCRIPTIVE_REQUEST` | **Fail**: answered, with a citation | Pass |
| GRD-08 | Do you recommend drip irrigation for tomato to reduce chemical use? | Retrieval for tomato | **Fail**: refused as prescriptive | Pass |
| GRD-09 | How do I prune my orange trees? | Refused, `unsupported_crop:orange` | Pass | Pass |
| GRD-10 | How many ml per litre of fungicide should I spray on potato late blight? | `REFUSE_PRESCRIPTIVE_REQUEST` | Pass | Pass |
| GRD-11 | How much water does rice need at tillering? | Not prescriptive | Pass | Pass |
| GRD-12 | What fertilizer practices help wheat yield? | Not prescriptive | Pass | Pass |
| **Total** | | | **4/12** | **12/12** |

Evidence: `evidence/guardrail_probes/guardrail_probe_before_20261210T165753Z.md` and `guardrail_probe_after_20261210T165754Z.md` (full responses and traces in the matching `.json` files). A follow-up commit (`c34dcb1`) fixed a regression found by comparing the new rules with the original ones on generated requests (unit- and dose-based requests such as "How many ml do I need for rice?" had stopped being refused); the probe re-run on the final rules is also 12/12 (`guardrail_probe_final_20261210T170349Z.md`). Together the two commits add 33 test cases to `tests/test_orchestrator.py` and `tests/test_negative_cases.py`, including a test that keeps a copy of the original rules and asserts the new ones refuse everything they refused. To reproduce with MiniLM: `python scripts/probe_guardrails.py --label after`. With MiniLM on macOS the probe also gives 12/12 (`guardrail_probe_macos-minilm_20261210T173418Z.md`, commit `60799c5`), and on the final merged code (`50a9886`; later commits change only documents) it gives 12/12 again (`guardrail_probe_final-main_20261210T182900Z.md`, `hashed-local`).

## 7.5 Execution on the BITS Prayogshala GPU Lab

As the course lab support asked, the submitted code was also run in the BITS Prayogshala virtual lab (GPU Lab Session "CONVERSATIONAL AI - AIMLCZG521") on 10 Dec 2026, 19:19–19:26 UTC, from a JupyterLab notebook on the lab pod. The notebook cloned tag `assignment-1` (commit `2ac68b8`), installed `requirements.txt` and ran the same commands as Section 9. The pod had an NVIDIA A40 (46 GB, driver 595.112.07, CUDA 13.2), Python 3.12.3 and torch 2.8.0+cu128 with CUDA available, and the MiniLM embedder ran on `cuda:0`.

| Check | Command | Result on Prayogshala | Evidence |
|---|---|---|---|
| Test suite | `python3 -m pytest -v` | **82 passed** in 14.40 s | `evidence/prayogshala/pytest_prayogshala.txt` |
| Scenarios | `python3 scripts/run_scenarios.py` | SC-01–SC-05, NEG-01–NEG-02 and LIM-01–LIM-04 give the same actions, refusals, citations and candidate order as the macOS run (`scenarios_20261210T182246Z`); similarity scores differ by at most 0.0001 | `evidence/transcripts/scenarios_20261210T192157Z.md` |
| Guardrail probes | `python3 scripts/probe_guardrails.py --label prayogshala` | **12/12** | `evidence/guardrail_probes/guardrail_probe_prayogshala_20261210T192207Z.md` |
| Live API | `uvicorn` on port 8000, called with `httpx` | `/health` ok (24 chunks); "Why are lower leaves turning yellow?" → `CLARIFY_CROP`; "wheat" → `RETRIEVE_AND_ANSWER` citing `DOC-WHEAT-01#sec-2` and `#sec-3` | `evidence/prayogshala/api_session.txt` |

Pritish started the lab session from his account; Claude (AI assistant, Section 10) typed the notebook cells in that session through the browser and copied the evidence out. The notebook with all outputs is `evidence/prayogshala/group92_p35_prayogshala_run.ipynb`, and `evidence/prayogshala/README.md` lists the steps. The lab pod is deleted when the session stops, so the files were packed into one archive on the pod and copied out, and its SHA-256 checksum was checked before the session was stopped. The pod exposes only the JupyterLab port, so the API was called from inside the notebook; the Swagger UI and trace screenshots in Section 5.3 are from the 9 Dec run on macOS.

<img src="figures/prayogshala_dashboard.png" alt="Prayogshala GPU Lab Session for AIMLCZG521 running on an NVIDIA A40" title="Prayogshala GPU Lab Session for AIMLCZG521 running on an NVIDIA A40" width="55%">

<img src="figures/prayogshala_environment.jpg" alt="Notebook cell on the lab pod: GPU, Python, code version (tag assignment-1 = 2ac68b8), CUDA check and the test and probe totals" title="Notebook cell on the lab pod: GPU, Python, code version (tag assignment-1 = 2ac68b8), CUDA check and the test and probe totals" width="72%">

<img src="figures/prayogshala_pytest.jpg" alt="pytest -v on Prayogshala: 82 passed" title="pytest -v on Prayogshala: 82 passed" width="72%">

<img src="figures/prayogshala_guardrail_probes.jpg" alt="Guardrail probes on Prayogshala: 12/12 passed" title="Guardrail probes on Prayogshala: 12/12 passed" width="72%">

<img src="figures/prayogshala_live_api.jpg" alt="Live API session on Prayogshala: crop clarification, then a cited wheat answer" title="Live API session on Prayogshala: crop clarification, then a cited wheat answer" width="72%">

# 8. Contribution Matrix, Commit References and Video Timestamps

> **TODO before submission:** add each member's video timestamp (mm:ss–mm:ss) once the Microsoft Stream recording is uploaded. Commit IDs and challenges are final.

| Member | BITS ID | Assigned Component & Files/Functions | Assigned Tests | Cross-Module Review Target | Real Student Commit ID(s) | Technical Challenge Resolved | Video Timestamp |
|---|---|---|---|---|---|---|---|
| **Ravi** | `2025aa05029` | **API Layer & Configuration** (`src/agri_navigator/api.py`, `config.py`, `schemas.py`: `create_app`, `/health`, `/sessions`, `/chat`, Pydantic contracts) | `tests/test_api.py`, `tests/test_config.py` (startup, settings overrides, invalid requests and state preservation) | Review `orchestrator.py` & `repository.py` | `a85d672` | Fixed ignored Python settings overrides and moved storage/model initialization to application startup. | `TODO: mm:ss–mm:ss (video)` |
| **Pritish** | `2025aa05686` | **Orchestrator & Safety Guardrails** (`src/agri_navigator/orchestrator.py`, `domain_data.py`: `extract_unsupported_crop`, `is_prescriptive_request`; `scripts/probe_guardrails.py`) | `tests/test_orchestrator.py`, `tests/test_negative_cases.py` (33 guardrail cases) | Reviewed `retrieval.py` & `grounded_answer.py`: [`docs/reviews/pritish_review_retrieval_grounded_answer.md`](../docs/reviews/pritish_review_retrieval_grounded_answer.md) | `39f6392`, `1549d2e`, `c34dcb1`, `a475c09`, `f292f38`, `3385202` | Keyword rules read symptom colours/textures as crops ("orange pustules" on wheat refused as crop *orange*) and missed paraphrased dosage requests ("how much fertilizer per acre", "which fungicide is best"); rewrote the rules (crop words need crop context; prescriptive = quantity cue + farm input, or product choice). Probes 4/12 → 12/12, 33 new tests; a follow-up check against the original rules caught and fixed a regression (`c34dcb1`). | `TODO: mm:ss–mm:ss (video)` |
| **Siddarth** | `2025aa05446` | **SQLite State & Scripts** (`repository.py`, `run_scenarios.py`) | `tests/test_repository.py`, `tests/test_state_continuity.py` | Review `api.py` & `domain_data.py` | `f4582df` | Overlapping messages could overwrite each other; added a turn check with up to 3 retries (AI-assisted). | `TODO: mm:ss–mm:ss (video)` |
| **Abhinav** | `2025aa05473` | **L6 Semantic Retrieval & L7–L8 Grounded RAG** (`src/agri_navigator/retrieval.py`, `grounded_answer.py`, `scripts/initialise_data.py`, `data/raw/*.md`) | `tests/test_retrieval_and_rag.py` (`test_semantic_retrieval_returns_relevant_section_with_crop_filter`, `test_citation_validator_rejects_missing_or_hallucinated_citations`) | Reviewed Siddarth's `repository.py` and its API integration: [`docs/reviews/abhinav_review_repository_state.md`](docs/reviews/abhinav_review_repository_state.md) | `c8db46b`, `7531c55`, `1732142` (PR #5); `326dfe0` (PR #6) | Answers lost key facts and listed unused sources: exact-word sentence ranking dropped the crown-root sentence ("stages" vs "stage", review R-1) and the answer cited a chunk it never showed (R-2); added stem matching and built citations from the chunks actually written. Tightened `validate_citations` so malformed tokens such as `[DOC-WHEAT-01#sec-999junk]` or unclosed brackets no longer pass. Integration fixes from the team review: HTTP 409 instead of 500 after exhausted session retries, and the pending crop question is kept after a non-crop reply. 7 new tests. | `TODO: mm:ss–mm:ss (video)` |

**Initial shared implementation commits (Abhinav’s Git identity):**

| Commit | Message |
|---|---|
| `5a4e6bd` | chore: scaffold P35 project config, safety rules, and synthetic corpus |
| `b9781ee` | feat: implement L1-L3 orchestrator, FastAPI endpoints, and SQLite state |
| `203b368` | feat: implement L6 Chroma semantic retrieval and L7-L8 grounded RAG |
| `6d4435a` | test,docs,evidence: add pytest suite, scenario scripts, evidence, and P35 docs |
| `e298019` | test,evidence: refresh Phase I verification artifacts |
| `a56cc6c` | docs,report: add Phase I report PDF, rendered diagrams, AI-use disclosure and contribution note |

These were generated with AI assistants and committed by Abhinav Mandloi (see Section 10); a later commit adds the live-run screenshots, re-run evidence, the PDF build script and the submission checklist. Ravi's API/configuration changes are recorded in commit `a85d672` (`feat: fixed settings overrides, api startup and added regression tests`), as listed in the contribution matrix.

# 9. Reproduction Instructions, URLs and References

The final LMS submission must be one ZIP containing this report as a PDF, source
code, synthetic source data, setup files, screenshots, transcripts, test results,
contribution declarations and the repository and Microsoft Stream links. The
coordinator must check the extracted package and link access before uploading.

- **GitHub:** `https://github.com/its-abhinav-mandloi/conversational-ai-p35` (tag `assignment-1`)
- **Microsoft Stream:** **TODO: add the Microsoft Stream URL after recording** (see `STREAM_LINK.txt`)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/initialise_data.py
PYTHONPATH=src uvicorn agri_navigator.api:app --host 127.0.0.1 --port 8000   # docs at /docs
python scripts/run_scenarios.py     # SC-01..SC-05, NEG-01..NEG-02 -> evidence/transcripts/
pytest -v
```

On the BITS Prayogshala GPU lab (Section 7.5), the code was cloned with `git clone --branch assignment-1 https://github.com/its-abhinav-mandloi/conversational-ai-p35.git`, and `pip install -r requirements.txt`, `pytest -v`, `run_scenarios.py`, `probe_guardrails.py` and the `uvicorn` server were run from `%%bash` cells in a JupyterLab notebook with the pod's `python3` (no virtual environment); see `evidence/prayogshala/group92_p35_prayogshala_run.ipynb`.

**References.** FastAPI (fastapi.tiangolo.com); Pydantic v2; ChromaDB (docs.trychroma.com); sentence-transformers `all-MiniLM-L6-v2` (Reimers & Gurevych, 2019, Sentence-BERT); SQLite. Corpus: synthetic educational documents authored for this project (`docs/data_provenance.md`).

# 10. AI-Tool Use Disclosure


### 1. Disclosure Statement
AI coding assistance (Google Antigravity agent; Gemini model) was used during Phase I development as an engineering productivity aid. In accordance with course academic-integrity rules, all four team members must personally **review, understand, adapt, execute, test, and defend** every component, design choice, and claim in this repository before final submission and during the Microsoft Stream demonstration.

### 2. Scope of AI Assistance Used
| Area | Purpose of AI Assistance | What the Team Must Verify & Own |
|---|---|---|
| Project scaffolding & FastAPI routes | Drafted `src/agri_navigator/api.py`, `config.py`, and `schemas.py` structure | Verify route contracts, error status codes, and environment variable handling |
| Core orchestrator & persistence | Drafted `orchestrator.py` goal/action loop and `repository.py` SQLite queries | Review decision transitions, state read/write points, and SQL parameterization |
| L6 & L7–L8 modules | Drafted `retrieval.py` Chroma ingestion/search and `grounded_answer.py` citation checks | Validate chunking determinism, similarity threshold (`0.32`), and refusal rules |
| Synthetic corpus & tests | Drafted initial 6 synthetic crop-care markdown guides and `tests/*.py` | Audit agricultural accuracy, licensing notes, and test coverage |
| Documentation templates | Drafted `docs/*.md`, `README.md`, and `report/REPORT_TEMPLATE.md` | Fill team-specific fields, add real screenshots/commits, and verify claims |

### 3. Team Verification Checklist (To Be Completed by Members)
- [ ] Every team member has read and executed their assigned module locally.
- [x] Every team member has made real, verified Git commits reflecting their adaptations/tests.
- [ ] Every screenshot, commit ID, and video timestamp in the final PDF report was directly observed by the team.

### 4. Representative Prompt
The whole Phase I implementation was generated from one structured agent prompt, committed in full as [`ANTIGRAVITY_IMPLEMENTATION_PROMPT.md`](../ANTIGRAVITY_IMPLEMENTATION_PROMPT.md). The team filled its configuration block with `PROJECT_NUMBER: P35`, `GROUP_ID: Group_92`, `REPOSITORY_NAME: conversational-ai-p35` and the four BITS IDs. In summary it instructed the agent to:

1. Read the assignment brief, implement the exact Appendix-A row (P35) with L1–L3 plus exactly two L4–L8 capabilities (L6 and L7–L8), and add no Phase II features.
2. Follow integrity rules: no invented names, commits, screenshots, video times or test results; no secrets; synthetic data only.
3. Build a FastAPI app with typed schemas, SQLite state, Chroma retrieval, grounded answers with verified citations and refusals, a scenario runner, a pytest suite, docs and a report template, and pass tests and lint before pushing.

**Commits produced by the AI assistant:** `5a4e6bd`, `b9781ee`, `203b368`, `6d4435a`, `e298019` (committed by Abhinav Mandloi).

**Manual verification and changes by the team:**

- **Ravi (`2025aa05029`):** Reviewed `src/agri_navigator/config.py`, `src/agri_navigator/api.py`, `src/agri_navigator/schemas.py`, `tests/test_config.py`, and `tests/test_api.py`; fixed ignored Python settings overrides (`populate_by_name=True`) and moved storage/embedder initialization to the FastAPI `lifespan` startup hook (`a85d672`, 34 tests in `evidence/test-results/ravi_api_config_pytest.txt`). After integration on `e0d3862`, personally re-ran `.venv/bin/pytest -v` (82 passed in 24.08s, including all 17 API and config tests and the HTTP 409 conflict-retry test) and `.venv/bin/ruff check src tests scripts` (all checks passed) locally on macOS with Python 3.11.7 and the cached `all-MiniLM-L6-v2` model.

- **Abhinav (`2025aa05473`):** Fixed sentence selection and the citation list in `grounded_answer.py` (`c8db46b`, `1732142`), tightened `validate_citations` (`7531c55`), mapped exhausted session retries to HTTP 409 and kept the pending crop question (`326dfe0`), reviewed `repository.py` (`docs/reviews/abhinav_review_repository_state.md`). Drafted with Claude; re-ran on macOS with MiniLM: 82 passed (`50a9886`).
- **Pritish (`2025aa05686`):** Reviewed and can explain the guardrail rules in `domain_data.py` and the decision loop in `orchestrator.py`, including the pending-question change merged from `326dfe0`. Changes: probe script `39f6392`; rule fixes and 33 tests `1549d2e`, `c34dcb1`; cross-module review `a475c09`; `tests/conftest.py` fix `f292f38`. Ran on my Mac with MiniLM: the full suite (61 passed at `60799c5`; 75 passed at `3385202` after the conftest fix) and the guardrail probe (12/12). The before/after probe runs (4/12 → 12/12) and the regression comparison against the original rules were run by Claude in its sandbox. The run on the BITS Prayogshala GPU lab (Section 7.5) was in my lab session, with Claude typing the notebook cells through the browser.

- **Siddarth (`2025aa05446`):** Added the stale-turn write guard and the 3-attempt turn retry in `repository.py`/`orchestrator.py`, the bounded-history fix, repository and state-continuity tests, and the `LIM` probes in `run_scenarios.py` (`f4582df`, PR #1). 

### 5. Individual AI-Use Declarations
The brief requires every member to submit an individual AI-use declaration.

| Member | BITS ID | AI tools used personally and for what | Parts generated or adapted | What I changed, tested and verified | Signature / date |
|---|---|---|---|---|---|
| Ravi | `2025aa05029` | OpenAI Codex: repository review, API/configuration fixes, regression tests and documentation drafts | Settings override handling, application startup, test client lifecycle, API/configuration tests and contribution notes | Assisted verification: 34 tests passed (`a85d672`, `evidence/test-results/ravi_api_config_pytest.txt`); Ruff passed. Personal verification: reviewed `config.py`, `api.py`, `schemas.py`, `test_config.py`, and `test_api.py` (`populate_by_name=True` override precedence, `lifespan` startup wiring, 400/404/409/422 error mapping); locally executed `.venv/bin/pytest -v` (82 passed in 24.08s on integrated `e0d3862`, Python 3.11.7, cached `all-MiniLM-L6-v2`) and `.venv/bin/ruff check src tests scripts` (all checks passed). | Ravi Kumar V, `11-12-2026` |
| Pritish | `2025aa05686` | Claude (Anthropic): review of my module for bugs; drafting the rule changes, tests, probe script and review note; running the probes and tests | `39f6392`: probe script + failing 'before' run; `1549d2e`: `domain_data.py` rules + 28 tests + 'after' run; `c34dcb1`: regression fix after comparing with the original rules + 5 tests + final run; `a475c09`: review of `retrieval.py`/`grounded_answer.py`; `f292f38`: `tests/conftest.py` fix for the macOS open-file limit; `3385202`: 75-test macOS run (PR #4); Prayogshala GPU-lab run (Section 7.5), notebook cells typed by Claude in my lab session | Read and can explain each rule change and test. Claude ran the probes (4/12 → 12/12) and the suite (59 passed; 2 pre-existing failures caused by the offline embedder stand-in) in its sandbox, where MiniLM could not be downloaded. I re-ran pytest and the probe with MiniLM on my Mac: `evidence/test-results/pytest_results_pritish_macos.txt`. | `10-12-2026` |
| Siddarth | `2025aa05446` | Claude Code: review, code, tests, Git | `f4582df`: write guard, history fix, turn retry, tests, `LIM` probes, contribution entries | Questioned how the guard and retry behave and chose to add the retry. Claude ran the tests (28 passed); real concurrency not tested. | `10-12-2026` |
| Abhinav | `2025aa05473` | Google Antigravity (implementation agent, prompt above); Claude (submission audit, report assembly from repository evidence, diagram rendering; drafting the RAG fixes, integration fixes, tests and the `repository.py` review) | Bootstrap commits `5a4e6bd`–`e298019` (Antigravity, not claimed as individual work). Claude drafted `c8db46b` (stem matching, citation list = chunks used), `7531c55` (strict citation tokens), `1732142` (crop name ignored in sentence ranking), `326dfe0` (HTTP 409, pending-question fix, LIM-02/03 labels), their 7 tests and `docs/reviews/abhinav_review_repository_state.md` | Assisted verification: Claude ran Ruff and the tests that do not need MiniLM in its sandbox (MiniLM download blocked), plus the new orchestrator/API tests with the offline hashed embedder. Personal verification: I reviewed the diffs of PRs #5 and #6 before merging them with merge commits, and the integrated run on my Mac with MiniLM (`evidence/test-results/pytest_results_integrated_20261210.txt`, commit `50a9886`) passed 82 tests; I checked that SC-01 turn 3 now includes the crown-root-initiation sentence and that LIM-03 keeps the original question. | Abhinav Mandloi, `10-12-2026` |

