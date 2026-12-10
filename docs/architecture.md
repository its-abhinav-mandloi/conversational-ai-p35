# System architecture — P35: Agricultural Knowledge Navigator

## 1. Request and decision flow (L1–L3, L6, L7–L8)

```mermaid
flowchart TD
    U["User Input (POST /chat)"] --> N["Input Normalization & Validation (normalize_user_input)"]
    N -->|Empty / Control-Only / >1000 chars| ERR400["HTTP 400 InvalidInputError"]
    N -->|Normalized Text| SR["Read SQLite Session State (active_crop_type, pending_clarification, pending_query)"]
    SR -->|Unknown session_id| ERR404["HTTP 404 SessionNotFoundError"]
    SR --> DL{"Explicit Goal / Action Decision Loop"}

    DL -->|Prescriptive dosage/spray query| ACT_PRESC["REFUSE_PRESCRIPTIVE_REQUEST"]
    DL -->|Greeting or Help| ACT_GREET["GREET_OR_HELP"]
    DL -->|Crop query missing crop_type| ACT_CLARIFY["CLARIFY_CROP (save pending_query)"]
    DL -->|Unsupported crop or off-topic| ACT_OOS["REFUSE_INSUFFICIENT_EVIDENCE"]
    DL -->|Supported crop / clarification reply / general soil-IPM| ACT_RET["RETRIEVE_AND_ANSWER"]

    ACT_RET --> L6["L6 Semantic Retrieval (all-MiniLM-L6-v2 + Chroma Top-K + Crop Filter + Threshold >= 0.32)"]
    L6 -->|0 chunks >= threshold| ACT_OOS
    L6 -->|Accepted chunks| L78["L7-L8 Grounded Answer Synthesizer (local-only extractive OR optional LLM)"]
    L78 --> VAL["Post-Generation Citation & Schema Validation (validate_citations + ChatResponse)"]
    ACT_PRESC --> VAL
    ACT_GREET --> VAL
    ACT_CLARIFY --> VAL
    ACT_OOS --> VAL

    VAL --> SW["Atomic SQLite Write (sessions, messages, trace_events) + JSON Log"]
    SW --> RESP["Typed ChatResponse (answer, citations, disclaimer, trace)"]
```

## 2. Components and conversation-state data flow

```mermaid
flowchart LR
    Client["Evaluator / Client / Script"] -->|REST JSON| API["api.py (FastAPI Endpoints)"]
    API -->|read/create| REPO["repository.py (SQLiteRepository)"]
    API -->|handle_turn| ORCH["orchestrator.py (AgriNavigatorOrchestrator)"]

    ORCH -->|1. READ: active_crop, pending_clarification, pending_query, history| REPO
    ORCH -->|"2. L6 search(query, crop_filter)"| RET["retrieval.py (SemanticRetriever)"]
    RET -->|load & chunk on init| RAW["data/raw/*.md (6 Permitted Educational Docs)"]
    RET <-->|cosine query / persistent vectors| CHROMA["data/processed/chroma_db (ChromaDB)"]

    ORCH -->|"3. L7-L8 synthesize(query, chunks)"| RAG["grounded_answer.py (GroundedAnswerSynthesizer)"]
    RAG -.->|optional when configured| EXT["Optional OpenAI / Ollama (fallback on unavailable)"]

    ORCH -->|4. UPDATE: active_crop, pending_clarification, messages, TurnTrace| REPO
    REPO <-->|parameterized SQL transactions| SQLITE["data/processed/agri_navigator.db (SQLite)"]
```

## 3. Components

| Component | File | Input | Output | What it does |
|---|---|---|---|---|
| API | `src/agri_navigator/api.py` | HTTP JSON (`ChatRequest`, `session_id`) | `HealthResponse`, `SessionCreateResponse`, `SessionDetailResponse`, `ChatResponse`, `list[TurnTrace]` | Defines the routes, builds the shared objects at startup, maps errors to HTTP 400, 404 and 409, and serves Swagger UI at `/docs`. |
| Orchestrator (L1–L3) | `src/agri_navigator/orchestrator.py` | `session_id`, `raw_message`, `llm_mode_override` | `ChatResponse` with its `TurnTrace` | Cleans the input, runs the guardrail checks, picks the action, carries the crop question across turns, and logs each turn as JSON. |
| Repository | `src/agri_navigator/repository.py` | `session_id`, turn updates, `TurnTrace` | `SessionState`, `SessionDetailResponse`, `list[TurnTrace]` | Stores sessions, recent messages and traces in SQLite with parameterized SQL. Each turn is saved in one transaction. |
| Retriever (L6) | `src/agri_navigator/retrieval.py` | `query`, `crop_filter`, `top_k`, `min_similarity` | `(list[RetrievedChunk], list[RetrievalCandidate])` | Splits the documents into sections (`DOC-ID#sec-N`), embeds them with `all-MiniLM-L6-v2`, queries Chroma and applies the threshold. |
| Answer writer (L7–L8) | `src/agri_navigator/grounded_answer.py` | `query`, `crop_label`, accepted `RetrievedChunk`s | `GroundedAnswerResult` | Writes the answer from the retrieved sections only, adds `[DOC-ID#sec-N]` citations and the non-prescriptive note, checks the citations (`validate_citations`), and falls back to `local-only` if the optional LLM fails. |
| Domain rules | `src/agri_navigator/domain_data.py` | Normalized text | Crop name, unsupported crop, prescriptive / greeting / farming flags | Keyword and regex rules for the crop names (`wheat`, `rice`, `tomato`, `maize`, `potato`, `general`) and the guardrails for unsupported crops and dosage requests. |

## 4. When state is read and updated
1. **New session (`POST /sessions`):** adds a `sessions` row with `active_crop_type = NULL`, `pending_clarification = 0`, `pending_query = NULL` and `turn_count = 0`.
2. **Before deciding (`orchestrator.handle_turn`):** reads the `SessionState` and the most recent messages (`get_recent_messages`, up to `2 * max_history_turns` rows).
3. **Asking for the crop (`CLARIFY_CROP`):** sets `pending_clarification = 1` and saves the user's question in `pending_query`, so the next turn still has it. If the reply is not a crop, the question stays saved and the bot asks again.
4. **Answering (`RETRIEVE_AND_ANSWER`):** uses the saved `pending_query` with the crop the user just named (or the `active_crop_type` for a follow-up), sets `pending_clarification = 0` and `pending_query = NULL`, updates `active_crop_type`, and saves both messages and the `TurnTrace` in one SQLite transaction.

## 5. Latency, reliability and cost
- **Latency:** the MiniLM model (`all-MiniLM-L6-v2`, 384 dimensions) is loaded once when the app starts (`AppContainer`). After that, every turn took under 75 ms in the 10 Dec scenario runs on macOS and on the Prayogshala lab, with no network calls.
- **Reliability:** `local-only` mode gives the same answer for the same input and works offline once the model is cached. If `openai` or `ollama` is selected but not configured or not reachable, the turn records `ProviderUnavailableError` in `TurnTrace.error_class` and answers in `local-only` mode (NEG-02).
- **Cost:** no API cost in the default `local-only` mode. The index holds 24 sections and the SQLite file stays small.
