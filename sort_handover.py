"""Sort an Aira handover into a small, scannable summary for the human team."""

import re

# Checked in this order; the first type with a matching pattern wins.
# Word boundaries stop short keywords ("dr", "rate") matching inside other words
# ("address", "accurate"); trailing \w* lets "pricing", "booking" etc. match.
_TYPE_PATTERNS = [
    ("doctor", r"\bdoctors?\b|\bdr\b|\bconsult\w*"),  # also covers "doctor se baat"
    ("home_collection", r"\bhome\b|\bghar\b|\bcollection\b|\bpick[- ]?up\b"),
    ("booking", r"\bbook\w*|\bslots?\b|\bappointments?\b"),
    ("price", r"\bpric\w*|\bcharges?\b|\bcost\w*|\bkitna\b|\brates?\b"),
]
_TYPE_PATTERNS = [(t, re.compile(p, re.IGNORECASE)) for t, p in _TYPE_PATTERNS]

# Urgent symptoms: the ticket's list, plus breathing phrases and Hindi/Hinglish.
# Hindi words are kept to specific phrases ("khoon beh", not bare "khoon") so that
# "khoon ki jaanch" (blood test) and "breathing exercise" don't raise false alarms.
_URGENT_PHRASES = [
    # From the ticket
    r"\bchest\s+pain\b",
    r"\bbreathless\w*",
    r"\bfaint\w*",
    r"\bbleed\w*",
    r"\bemergenc\w*",
    # Breathing, English
    r"\b(?:difficulty|trouble|problem|struggling)\s+(?:in\s+|with\s+)?breathing\b",
    r"\bshort(?:ness)?\s+of\s+breath\b",
    r"\b(?:can[’']?t|cannot|unable\s+to)\s+breathe\b",
    r"\bhard\s+to\s+breathe\b",
    # Hindi / Hinglish
    r"\b(?:seene|seena|chhati|chaati|chati)\s+(?:mein|me|main)\s+dard\b",
    r"\bsaans\s+(?:lene\s+)?(?:mein|me|main)\s+(?:takleef|dikkat|problem|mushkil)\b",
    r"\bsaans\s+(?:phool|nahi|ruk)\w*",
    r"\bbehosh\w*",
    r"\bkhoon\s+(?:beh|bah|nikal|aa)\w*",
]
_URGENT_PATTERN = re.compile("|".join(_URGENT_PHRASES), re.IGNORECASE)



def _classify(reason):
    for type_name, pattern in _TYPE_PATTERNS:
        if pattern.search(reason):
            return type_name
    return "other"


def _mask_phone(phone):
    """'919876543214' -> '+91 98xxx xx214'. Returns None if there aren't 10 digits."""
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) < 10:
        return None
    digits = digits[-10:]  # drop the 91 / 0 country or trunk prefix
    return f"+91 {digits[:2]}xxx xx{digits[-3:]}"


def _short_name(name):
    parts = (name or "").split()
    if not parts:
        return "Patient"
    if len(parts) == 1:
        return parts[0]
    return f"{parts[0]} {parts[-1][0].upper()}."


def sort_handover(reason, phone, name):
    reason = reason or ""
    type_name = _classify(reason)
    return {
        "type": type_name,
        "urgent": type_name == "doctor" or bool(_URGENT_PATTERN.search(reason)),
        "phone": _mask_phone(phone),
        "name": _short_name(name),
    }
