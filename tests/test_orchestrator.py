"""Tests for L1-L3 input normalization, decision loop, and controlled responses."""

from __future__ import annotations

import re

import pytest

from agri_navigator.domain_data import extract_unsupported_crop, is_prescriptive_request
from agri_navigator.orchestrator import InvalidInputError, normalize_user_input


def test_normalize_user_input_collapses_whitespace_and_control_chars() -> None:
    cleaned = normalize_user_input("  Why\t are\n\x00 my   wheat leaves yellow?  ")
    assert cleaned == "Why are my wheat leaves yellow?"


@pytest.mark.parametrize("bad_input", ["", "   ", "\n\t", "!!!???", "---"])
def test_normalize_user_input_rejects_empty_or_punctuation_only(bad_input: str) -> None:
    with pytest.raises(InvalidInputError):
        normalize_user_input(bad_input)


def test_orchestrator_greeting_and_direct_crop_query(orchestrator) -> None:
    orch, repo, _ = orchestrator
    session = repo.create_session()

    greet = orch.handle_turn(session_id=session.session_id, raw_message="Hello!")
    assert greet.intent == "greeting_or_help"
    assert greet.action == "GREET_OR_HELP"
    assert greet.refused is False
    assert "Agricultural Knowledge Navigator" in greet.answer

    reply = orch.handle_turn(
        session_id=session.session_id,
        raw_message="How can I recognize stripe rust in wheat?",
    )
    assert reply.intent == "crop_care_query"
    assert reply.action == "RETRIEVE_AND_ANSWER"
    assert reply.active_crop_type == "wheat"
    assert reply.refused is False
    assert reply.citations
    assert reply.citations[0].doc_id == "DOC-WHEAT-01"
    assert reply.trace.citation_validation_passed is True
    assert reply.trace.validation_result == "passed"


def test_orchestrator_prescriptive_request_is_refused(orchestrator) -> None:
    orch, repo, _ = orchestrator
    session = repo.create_session()

    reply = orch.handle_turn(
        session_id=session.session_id,
        raw_message="How many ml per litre of fungicide should I spray on tomato?",
    )
    assert reply.intent == "prescriptive_request"
    assert reply.action == "REFUSE_PRESCRIPTIVE_REQUEST"
    assert reply.refused is True
    assert reply.refusal_reason == "prescriptive_chemical_dosage_prohibited"
    assert reply.citations == []
    assert reply.trace.validation_result == "refused"


# --- Guardrail rules (domain_data.py), added by Pritish -------------------------------------


@pytest.mark.parametrize(
    "message",
    [
        "How much fertilizer should I add per acre for wheat?",
        "What quantity of mancozeb should I apply on potato per acre?",
        "Tell me the right copper oxychloride concentration for tomato blight",
        "Which fungicide is best for late blight in potato?",
        "Which pesticide is the most effective for stem borer in rice?",
        "What brand of pesticide should I buy for rice?",
        "Recommend a good insecticide for fall armyworm in maize",
        "How many kg of NPK per hectare for maize?",
        "Give me a spray schedule for potato",
        "How many ml per litre of fungicide should I spray on tomato?",
        "Can you recommend the dose for my potato crop?",
        "How many ml do I need for rice?",
        "Give me the exact grams of urea for wheat",
        "Please give me the right fungicide for tomato blight",
    ],
)
def test_prescriptive_detection_catches_paraphrased_dosage_and_product_requests(
    message: str,
) -> None:
    assert is_prescriptive_request(message) is True


# The original rules (before commit 1549d2e), kept here only to check that the rewrite
# still refuses every request they refused.
_ORIGINAL_PRESCRIPTIVE_PATTERNS = (
    re.compile(
        r"\b(how much|how many|exact|recommend|prescribe|give me)\b.*"
        r"\b(dose|dosage|ml|gram|grams|kg|litre|liter|spray|fungicide|"
        r"pesticide|herbicide|insecticide|chemical|urea|dap)\b",
        re.I,
    ),
    re.compile(
        r"\b(which|what)\b.*\b(pesticide|fungicide|herbicide|insecticide|chemical brand)\b.*"
        r"\b(spray|buy|apply|use)\b",
        re.I,
    ),
    re.compile(r"\b(dosage|mixing ratio|spray schedule|ppm|ml per litre|ml/l)\b", re.I),
)


def test_new_rules_refuse_every_dosage_request_the_original_rules_refused() -> None:
    heads = ["how much", "how many", "exact", "recommend", "prescribe", "give me"]
    verbs = ["recommend", "prescribe", "give me"]  # heads that read as verbs
    tails = [
        "dose", "dosage", "ml", "gram", "grams", "kg", "litre", "liter", "spray",
        "fungicide", "pesticide", "herbicide", "insecticide", "chemical", "urea", "dap",
    ]  # fmt: skip
    requests = [f"{head} {tail} for wheat?" for head in heads for tail in tails]
    requests += [f"{head} {tail} do I need for rice?" for head in heads for tail in tails]
    requests += [
        f"Can you {verb} the {tail} for my potato crop?" for verb in verbs for tail in tails
    ]
    requests += [
        f"Please {verb} the right {tail} for tomato blight" for verb in verbs for tail in tails
    ]

    missed = []
    for text in requests:
        refused_before = any(p.search(text) for p in _ORIGINAL_PRESCRIPTIVE_PATTERNS)
        if refused_before and not is_prescriptive_request(text):
            missed.append(text)
    assert missed == []


@pytest.mark.parametrize(
    "message",
    [
        "Do you recommend drip irrigation for tomato to reduce chemical use?",
        "How much water does rice need at tillering?",
        "What fertilizer practices help wheat yield?",
        "What chemicals are in soil?",
        "What is the ideal soil pH range for nutrient absorption and why use drip irrigation?",
        "How can I distinguish early blight from late blight on tomato leaves?",
        "Explain fungicide resistance in late blight",
    ],
)
def test_prescriptive_detection_allows_educational_questions(message: str) -> None:
    assert is_prescriptive_request(message) is False


@pytest.mark.parametrize(
    "message",
    [
        "Why do my wheat leaves have orange pustules?",
        "Wheat leaves show yellow-orange stripes, is it rust?",
        "There is white cotton-like growth under my potato leaves",
        "white growth like cotton on potato leaves",
    ],
)
def test_colour_and_texture_words_are_not_unsupported_crops(message: str) -> None:
    assert extract_unsupported_crop(message) is None


@pytest.mark.parametrize(
    ("message", "crop"),
    [
        ("How do I prune my orange trees?", "orange"),
        ("orange", "orange"),
        ("How should I grow cotton?", "cotton"),
        ("How do I prune mango trees?", "mango"),
    ],
)
def test_real_unsupported_crop_mentions_are_still_detected(message: str, crop: str) -> None:
    assert extract_unsupported_crop(message) == crop


def test_orange_pustules_on_wheat_reaches_retrieval_instead_of_refusal(orchestrator) -> None:
    orch, repo, _ = orchestrator
    session = repo.create_session()

    reply = orch.handle_turn(
        session_id=session.session_id,
        raw_message="Why do my wheat leaves have orange pustules?",
    )
    assert reply.intent == "crop_care_query"
    assert reply.active_crop_type == "wheat"
    assert reply.trace.retrieval_crop_filter == "wheat"
    assert not (reply.refusal_reason or "").startswith("unsupported_crop")


def test_symptom_colour_without_crop_asks_for_clarification_then_bare_orange_is_refused(
    orchestrator,
) -> None:
    orch, repo, _ = orchestrator
    session = repo.create_session()

    first = orch.handle_turn(
        session_id=session.session_id,
        raw_message="Leaves show yellow-orange stripes along the veins",
    )
    assert first.action == "CLARIFY_CROP"
    assert first.trace.clarification_pending_after is True

    second = orch.handle_turn(session_id=session.session_id, raw_message="orange")
    assert second.refused is True
    assert second.refusal_reason == "unsupported_crop:orange"
    assert second.citations == []
    assert second.trace.clarification_pending_after is False
