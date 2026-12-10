"""Tests for L6 semantic retrieval, chunking, thresholding, and L7-L8 citation validation."""

from __future__ import annotations

from agri_navigator.config import PROJECT_ROOT
from agri_navigator.grounded_answer import validate_citations
from agri_navigator.retrieval import RetrievedChunk, load_corpus_chunks


def test_deterministic_chunking_produces_stable_ids() -> None:
    chunks_first = load_corpus_chunks(PROJECT_ROOT / "data" / "raw")
    chunks_second = load_corpus_chunks(PROJECT_ROOT / "data" / "raw")
    assert len(chunks_first) == 24
    assert [c.chunk_id for c in chunks_first] == [c.chunk_id for c in chunks_second]
    assert "DOC-WHEAT-01#sec-1" in [c.chunk_id for c in chunks_first]
    assert "DOC-SOIL-01#sec-2" in [c.chunk_id for c in chunks_first]


def test_semantic_retrieval_returns_relevant_section_with_crop_filter(orchestrator) -> None:
    _, _, retriever = orchestrator
    accepted, candidates = retriever.search(
        "blossom end rot sunken dark patch on fruit",
        crop_filter="tomato",
    )
    assert candidates
    assert accepted
    assert accepted[0].chunk_id == "DOC-TOMATO-01#sec-2"
    assert accepted[0].similarity_score >= 0.32


def test_semantic_retrieval_score_threshold_rejects_unrelated_query(orchestrator) -> None:
    _, _, retriever = orchestrator
    accepted, candidates = retriever.search(
        "quantum entanglement superconductivity equations",
        crop_filter=None,
        min_similarity=0.35,
    )
    assert candidates
    assert accepted == []
    assert all(not c.accepted for c in candidates)


def test_citation_validator_rejects_missing_or_hallucinated_citations() -> None:
    allowed = [
        RetrievedChunk(
            chunk_id="DOC-RICE-01#sec-1",
            doc_id="DOC-RICE-01",
            title="Rice Paddy Management Educational Primer",
            crop_type="rice",
            section="Section 1: Water Management and Alternate Wetting and Drying",
            text="Alternate Wetting and Drying saves water.",
            similarity_score=0.71,
            accepted=True,
        )
    ]
    assert validate_citations("AWD reduces water use [DOC-RICE-01#sec-1].", allowed) is True
    assert validate_citations("AWD reduces water use without a citation.", allowed) is False
    assert (
        validate_citations("Invented claim [DOC-FAKE-99#sec-1] and [DOC-RICE-01#sec-1].", allowed)
        is False
    )


# --- Abhinav: fixes for Pritish's review findings R-1 and R-2 -------------------------------

_WHEAT_IRRIGATION_BODY = (
    "Wheat requires balanced soil moisture rather than continuous standing water. "
    "In educational agronomy references, crown root initiation (around 20 to 25 days after "
    "sowing) is considered the most moisture-sensitive stage because primary root establishment "
    "determines tiller density. Secondary critical windows include late tillering, booting, "
    "flowering (anthesis), and the milk-to-dough grain-filling stages. Excess waterlogging in "
    "poorly drained soils reduces root aeration and can stunt early growth."
)


def _chunk(chunk_id: str, section: str, body: str, score: float) -> RetrievedChunk:
    doc_id = chunk_id.split("#", 1)[0]
    return RetrievedChunk(
        chunk_id=chunk_id,
        doc_id=doc_id,
        title="Wheat Crop-Care Educational Guide",
        crop_type="wheat",
        section=section,
        text=f"Wheat Crop-Care Educational Guide | Crop: wheat | {section}: {body}",
        similarity_score=score,
        accepted=True,
    )


def test_stem_matches_simple_plurals_only() -> None:
    from agri_navigator.grounded_answer import _stem

    assert _stem("stages") == _stem("stage") == "stage"
    assert _stem("varieties") == "variety"
    assert _stem("potatoes") == "potato"
    assert _stem("grass") == "grass"
    assert _stem("gas") == "gas"


def test_sentence_selection_keeps_key_sentence_for_plural_query() -> None:
    """R-1: "stages" in the query must match "stage" in the crown-root sentence."""
    from agri_navigator.grounded_answer import _select_relevant_sentences

    summary = _select_relevant_sentences(
        "What are the critical irrigation stages for it?", _WHEAT_IRRIGATION_BODY
    )
    assert "crown root initiation" in summary
    assert "Secondary critical windows" in summary
    assert "balanced soil moisture" not in summary


def test_local_answer_ignores_crop_prefix_when_selecting_sentences() -> None:
    """R-1 in the real pipeline: follow-ups arrive as "wheat: ...", and "wheat" must not let the
    first sentence ("Wheat requires ...") outrank the crown-root sentence."""
    from agri_navigator.config import Settings
    from agri_navigator.grounded_answer import GroundedAnswerSynthesizer

    chunks = [_chunk("DOC-WHEAT-01#sec-1", "Section 1: Irrigation", _WHEAT_IRRIGATION_BODY, 0.8)]
    result = GroundedAnswerSynthesizer(Settings(llm_mode="local-only")).synthesize(
        query="wheat: What are the critical irrigation stages for it?",
        crop_label="wheat",
        chunks=chunks,
    )
    assert "crown root initiation" in result.answer
    assert "Secondary critical windows" in result.answer
    assert "balanced soil moisture" not in result.answer


def test_local_answer_citations_match_chunks_used_in_text() -> None:
    """R-2: every listed citation appears in the answer, and vice versa."""
    import re

    from agri_navigator.config import Settings
    from agri_navigator.grounded_answer import GroundedAnswerSynthesizer

    chunks = [
        _chunk("DOC-WHEAT-01#sec-2", "Section 2: Leaf Yellowing", "Lower leaves turn yellow.", 0.6),
        _chunk("DOC-WHEAT-01#sec-3", "Section 3: Rust", "Rust shows yellow pustules.", 0.5),
        _chunk("DOC-WHEAT-01#sec-1", "Section 1: Irrigation", _WHEAT_IRRIGATION_BODY, 0.45),
    ]
    result = GroundedAnswerSynthesizer(Settings(llm_mode="local-only")).synthesize(
        query="Why are lower leaves turning yellow?", crop_label="wheat", chunks=chunks
    )
    listed = [c.source_id for c in result.citations]
    in_text = re.findall(r"\[(DOC-[A-Z0-9-]+#sec-\d+)\]", result.answer)
    assert listed == in_text == ["DOC-WHEAT-01#sec-2", "DOC-WHEAT-01#sec-3"]
    assert result.citation_validation_passed is True


def test_citation_validator_rejects_malformed_or_unavailable_tokens() -> None:
    allowed = [
        _chunk("DOC-WHEAT-01#sec-1", "Section 1: Irrigation", _WHEAT_IRRIGATION_BODY, 0.8),
    ]
    # Complete, allowed tokens (section-level and document-level) pass.
    assert validate_citations("Crown root stage [DOC-WHEAT-01#sec-1].", allowed) is True
    assert validate_citations("See the wheat guide [DOC-WHEAT-01].", allowed) is True
    # Junk after the section number, unclosed brackets, unavailable sections and lower-case
    # IDs are all rejected, even when a valid citation is also present.
    assert validate_citations("Claim [DOC-WHEAT-01#sec-999junk].", allowed) is False
    assert validate_citations("Claim [DOC-WHEAT-01#sec-1 without closing.", allowed) is False
    assert validate_citations("Claim [DOC-WHEAT-01#sec-9].", allowed) is False
    assert (
        validate_citations("Good [DOC-WHEAT-01#sec-1] and bad [DOC-WHEAT-01#sec-1x].", allowed)
        is False
    )
    assert validate_citations("Claim [doc-wheat-01#sec-1].", allowed) is False
