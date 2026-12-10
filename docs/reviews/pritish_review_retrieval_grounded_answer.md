# Cross-module review: `retrieval.py` and `grounded_answer.py`

- **Reviewer:** Pritish (`2025aa05686`), owner of `orchestrator.py` / `domain_data.py`
- **Module owner:** Abhinav (`2025aa05473`)
- **Date:** 10 Dec 2026
- **Scope:** how the orchestrator's `RETRIEVE_AND_ANSWER` action turns retrieved chunks into the answer text, checked against the recorded scenario evidence.

## What I checked
1. The call path from `AgriNavigatorOrchestrator` into `SemanticRetriever.search` (crop filter, threshold, sort by crop) and `GroundedAnswerSynthesizer.synthesize`.
2. `_compose_local_grounded_answer` and `_select_relevant_sentences` (the default `local-only` answer builder).
3. `validate_citations` against the answers in `evidence/transcripts/latest_scenarios.md`.

The crop filter and citation validation behave as documented: every inline citation in the five scenarios is one of the retrieved chunks, and refusals carry no citations.

## Findings

### R-1: SC-01 turn 3 leaves out the most important sentence (bug, medium)
Question: *"What are the critical irrigation stages for it?"* (active crop wheat). The answer cites `DOC-WHEAT-01#sec-1` but leaves out the sentence that says crown root initiation is the most moisture-sensitive stage. It shows the first sentence and the "secondary critical windows" sentence instead.

Cause: `_select_relevant_sentences` keeps at most two sentences, ranked by exact word overlap with the query. The query says "stages" and the sentence says "stage", so the key sentence scores 0. I reproduced this by calling the function directly on the section text. It returns the same two sentences as the recorded transcript.

Suggested fix (owner's decision): compare simple word stems (strip a trailing "s"/"es") or allow a third sentence when the top scores tie.

### R-2: The citation list can include a source the answer never uses (minor)
`_build_citations` returns up to three chunks, but `_compose_local_grounded_answer` writes the answer from only the top two. In SC-01 turn 2 the response lists `DOC-WHEAT-01#sec-1` as a citation, but the answer text quotes only `#sec-2` and `#sec-3`. `validate_citations` still passes, because it only checks that the cited tokens in the text are allowed. A reader may assume all three sources were used.

Suggested fix: build the citation list from the same chunks that are written into the answer.

### R-3: Second bullet can be off-topic for the question (minor, by design)
The answer always shows two chunks. For *"Why are lower leaves turning yellow?"* (wheat), the second bullet is the rust-scouting section (score 0.507). It is relevant to yellow leaves in a broad sense, but it was not the question. A score-gap rule (drop the second chunk when it is far below the first) would keep answers tighter. Listed for Phase II, not a Phase I defect.

## Not changed
I did not edit `retrieval.py` or `grounded_answer.py`. These findings are for the module owner. R-1 is also listed under limitations in the report.
