"""Domain taxonomy, crop recognition helpers, and non-prescriptive safety rules."""

from __future__ import annotations

import re

EDUCATIONAL_DISCLAIMER = (
    "Educational information only: this guidance summarizes permitted crop-care reference "
    "documents and is non-prescriptive. Consult a local agricultural extension officer or "
    "accredited soil/plant laboratory before applying chemicals or site-specific treatments."
)

SUPPORTED_CROPS: tuple[str, ...] = ("wheat", "rice", "tomato", "maize", "potato")

CROP_ALIASES: dict[str, str] = {
    "wheat": "wheat",
    "triticum": "wheat",
    "rice": "rice",
    "paddy": "rice",
    "tomato": "tomato",
    "tomatoes": "tomato",
    "maize": "maize",
    "corn": "maize",
    "potato": "potato",
    "potatoes": "potato",
}

UNSUPPORTED_CROP_EXAMPLES: tuple[str, ...] = (
    "apple",
    "banana",
    "barley",
    "cabbage",
    "chili",
    "chilli",
    "citrus",
    "coffee",
    "cotton",
    "cucumber",
    "dragon fruit",
    "grape",
    "grapes",
    "groundnut",
    "mango",
    "millet",
    "onion",
    "orange",
    "peanut",
    "pepper",
    "soybean",
    "sugarcane",
    "sunflower",
    "tea",
)

# Crop names that growers also use as symptom colours ("orange pustules",
# "yellow-orange stripes"). These count as a crop mention only in crop context,
# otherwise a wheat rust question is refused as an "orange" question.
DESCRIPTOR_CROP_CONTEXT: dict[str, re.Pattern[str]] = {
    "orange": re.compile(
        r"^\W*orange\W*$"  # bare reply to the crop clarification question
        r"|\borange\s+(?:trees?|fruits?|orchards?|groves?|crops?|plants?|saplings?|seedlings?|peels?)\b",
        re.I,
    ),
}

# "cotton-like growth", "growth like cotton": the crop name describes a texture.
_LIKE_AFTER = re.compile(r"^[- ]?like\b", re.I)
_LIKE_BEFORE = re.compile(r"\blike\s+$", re.I)

GENERAL_SOIL_IPM_KEYWORDS: tuple[str, ...] = (
    "soil ph",
    "mulch",
    "mulching",
    "drip irrigation",
    "furrow irrigation",
    "integrated pest management",
    "ipm",
    "soil sampling",
    "soil moisture conservation",
)

AGRI_TOPIC_KEYWORDS: tuple[str, ...] = (
    "crop",
    "leaf",
    "leaves",
    "yellow",
    "yellowing",
    "chlorosis",
    "blight",
    "rust",
    "rot",
    "spot",
    "spots",
    "lesion",
    "lesions",
    "irrigate",
    "irrigation",
    "water",
    "watering",
    "flood",
    "moisture",
    "soil",
    "nutrient",
    "nitrogen",
    "phosphorus",
    "potassium",
    "calcium",
    "pest",
    "borer",
    "armyworm",
    "seed",
    "seedling",
    "tuber",
    "hilling",
    "earthing",
    "tiller",
    "tillering",
    "flowering",
    "pollination",
    "harvest",
    "storage",
    "grain",
    "pruning",
    "sucker",
    "wilt",
    "mulch",
    "fungal",
    "disease",
    "plant",
    "foliage",
    "silking",
    "tasseling",
    "panicle",
    "sprout",
    "canopy",
    "transplant",
)

# Farm inputs whose quantity, rate or product choice the assistant must not prescribe.
_INPUT_TERMS = (
    r"fertili[sz]ers?|urea|dap|npk|potash|mop|ssp|"
    r"pesticides?|fungicides?|herbicides?|insecticides?|weedicides?|nematicides?|"
    r"agrochemicals?|chemicals?|sprays?|"
    r"mancozeb|metalaxyl|carbendazim|copper oxychloride|copper sulph?ate|bordeaux mixture|"
    r"chlorothalonil|propiconazole|tebuconazole|hexaconazole|azoxystrobin|"
    r"chlorpyrifos|imidacloprid|cypermethrin|emamectin|glyphosate"
)

# Words that ask for an amount or rate rather than an explanation.
_QUANTITY_CUES = (
    r"how much|how many|what quantity|quantity of|amount of|how strong|"
    r"doses?|dosage|rates?|concentration|strength|mixing ratio|ratio|"
    r"per acre|per hectare|per ha|per litre|per liter|per plant|per tank|per pump|"
    r"kg/ha|kg per|g/l|ml/l|ml per|grams? per|ppm"
)

_INPUT_RE = re.compile(rf"\b(?:{_INPUT_TERMS})\b", re.I)
_QUANTITY_RE = re.compile(rf"\b(?:{_QUANTITY_CUES})(?!\w)", re.I)

# Requests to choose a product, or wording that is prescriptive on its own.
PRESCRIPTIVE_PATTERNS: tuple[re.Pattern[str], ...] = (
    # "Which fungicide is best ...", "What brand of pesticide should I buy ..."
    # "is/are" counts only with a choice word, so "What chemicals are in soil?" passes.
    re.compile(
        rf"\b(?:which|what)\s+(?:\w+\s+){{0,2}}?(?:{_INPUT_TERMS})\s+"
        r"(?:should|shall|to|do|can|could|would|will|works?|"
        r"(?:is|are)\s+(?:the\s+)?(?:most\s+)?"
        r"(?:best|better|good|effective|safe|recommended|suitable|right))\b",
        re.I,
    ),
    # "What product should I use ...": product/brand only with an action verb after it.
    re.compile(
        r"\b(?:which|what)\s+(?:\w+\s+)?(?:brands?|products?)\s+(?:should|to|do|can)\b",
        re.I,
    ),
    # "Recommend a good fungicide", "suggest any pesticide". The input must be the
    # object of the verb, so "recommend drip irrigation ... chemical use" is not matched.
    re.compile(
        r"\b(?:recommend|suggest|prescribe|name|give me|tell me|list)\s+(?:me\s+)?"
        r"(?:a|an|the|any|some)?\s*"
        r"(?:good\s+|suitable\s+|effective\s+|strong\s+|right\s+|exact\s+|correct\s+|proper\s+)?"
        rf"(?:{_INPUT_TERMS})\b",
        re.I,
    ),
    re.compile(rf"\b(?:best|exact)\s+(?:amount|quantity|{_INPUT_TERMS})\b", re.I),
    # An amount asked for in units ("how many ml", "give me the grams of urea"), even when
    # the input itself is not named. Kept from the original rules.
    re.compile(
        r"\b(?:how much|how many|exact|recommend|prescribe|give me)\b.*"
        r"\b(?:ml|grams?|gms?|kgs?|kilograms?|litres?|liters?)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:doses?|dosage|mixing ratio|spray schedule|ppm|ml per litre|ml/l|kg/ha|g/l)\b",
        re.I,
    ),
)

GREETING_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^(hi|hello|hey|good morning|good afternoon|good evening|namaste)[!. ]*$", re.I),
    re.compile(r"^(help|what can you do|how do you work|capabilities)[?.! ]*$", re.I),
)


def extract_supported_crop(text: str) -> str | None:
    """Return canonical supported crop name if explicitly mentioned in text."""
    lowered = text.lower()
    for alias, canonical in CROP_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", lowered):
            return canonical
    return None


def _is_descriptor_use(lowered: str, match: re.Match[str]) -> bool:
    """True when a crop word describes a colour or texture rather than naming the crop."""
    if _LIKE_AFTER.match(lowered[match.end() :]) or _LIKE_BEFORE.search(lowered[: match.start()]):
        return True
    context = DESCRIPTOR_CROP_CONTEXT.get(match.group(0))
    return context is not None and not context.search(lowered)


def extract_unsupported_crop(text: str) -> str | None:
    """Return unsupported crop name if user explicitly asks about an unindexed crop."""
    lowered = text.lower()
    for crop in UNSUPPORTED_CROP_EXAMPLES:
        for match in re.finditer(rf"\b{re.escape(crop)}\b", lowered):
            if not _is_descriptor_use(lowered, match):
                return crop
    return None


def is_general_soil_ipm_query(text: str) -> bool:
    """Return True when the query clearly targets general soil/irrigation/IPM concepts."""
    lowered = text.lower()
    return any(keyword in lowered for keyword in GENERAL_SOIL_IPM_KEYWORDS)


def is_prescriptive_request(text: str) -> bool:
    """Detect requests asking for chemical dosages, brand recommendations, or prescriptions.

    A request is prescriptive when it asks for an amount or rate of a farm input
    (both a quantity cue and an input term are present), asks which product to use,
    or uses wording such as "dosage" or "spray schedule".
    """
    if _QUANTITY_RE.search(text) and _INPUT_RE.search(text):
        return True
    return any(pattern.search(text) for pattern in PRESCRIPTIVE_PATTERNS)


def is_greeting_or_help(text: str) -> bool:
    """Detect simple greeting or help-seeking utterances."""
    return any(pattern.match(text.strip()) for pattern in GREETING_PATTERNS)


def is_agricultural_query(text: str) -> bool:
    """Return True if the text appears related to crops, soil, or plant care."""
    if extract_supported_crop(text) or extract_unsupported_crop(text):
        return True
    if is_general_soil_ipm_query(text):
        return True
    lowered = text.lower()
    return any(re.search(rf"\b{re.escape(kw)}\b", lowered) for kw in AGRI_TOPIC_KEYWORDS)
