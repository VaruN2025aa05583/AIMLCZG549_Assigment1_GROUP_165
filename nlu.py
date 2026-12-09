"""Rule-based language understanding: slot extraction, corrections, scope and confirmation."""
import re

# Always refused, at every step (security-sensitive wording).
RISKY = re.compile(r"\b(hack|bypass|circumvent|administrative privileges)\b", re.IGNORECASE)

# Refused only when the message contains no known application/role (so a justification such as
# "analyze stock data" is not rejected).
OFF_TOPIC = re.compile(
    r"\b(weather|joke|recipe|movie|news|stock|math|homework|game|delete|disable|payroll|vacation|"
    r"leave request|reimbursement|expense report)\b|\b(reset\s+(my\s+)?password|password reset)\b",
    re.IGNORECASE,
)

_FILLER = re.compile(r"^(?:i\s+)?(?:need|want|would like|am requesting|request)(?:\s+access)?(?:\s+to)?\s+", re.IGNORECASE)
_MARKER = re.compile(r"\b(?:for|because|so that|in order to)\b\s+", re.IGNORECASE)
_CORRECTION = re.compile(
    r"^(?:please\s+)?(?:change|correct|update|set)\s+(application|app|role|justification|business justification)"
    r"(?:\s+(?:to|=|:))?\s*:?[ ]*(.+)$", re.IGNORECASE)
_NATURAL_CORRECTION = re.compile(
    r"^(?:actually|sorry|oops)[,\s]+(?:my\s+)?(application|app|role|justification)\s+(?:is|should be|=)\s+(.+)$",
    re.IGNORECASE)
_YES = {"yes", "y", "yeah", "yep", "yup", "sure", "ok", "okay", "confirm", "submit", "proceed"}
_NO = {"no", "n", "nope", "cancel", "stop", "dont", "don't"}


def is_risky(text):
    return bool(RISKY.search(text))


def is_off_topic(text):
    return bool(OFF_TOPIC.search(text))


def clean_filler(text):
    """Drop leading phrases such as 'I need access to' before matching a single value."""
    return _FILLER.sub("", text.strip()).strip(" .")


def validate_justification(text):
    """Heuristic: at least 8 characters, one real word, and not a repeated character."""
    s = (text or "").strip()
    return len(s) >= 8 and bool(re.search(r"[A-Za-z]{3,}", s)) and len(set(s.lower().replace(" ", ""))) > 2


def _find(text, options):
    found = []
    for opt in sorted(options, key=len, reverse=True):
        if re.search(rf"(?<!\w){re.escape(opt)}(?!\w)", text, re.IGNORECASE) and \
                not any(opt.lower() in f.lower() for f in found):
            found.append(opt)
    return found


def extract_slots(text, applications, roles):
    """Find known application/role names and a justification ('for ...', 'because ...') in free text."""
    apps, rls = _find(text, applications), _find(text, roles)
    justification = None
    for m in _MARKER.finditer(text):
        candidate = text[m.end():].strip(" .")
        stripped = candidate
        for name in apps + rls:
            stripped = re.sub(re.escape(name), "", stripped, flags=re.IGNORECASE)
        if validate_justification(stripped):
            justification = candidate
            break
    return {"applications": apps, "roles": rls, "justification": justification}


def parse_correction(text):
    """Recognise 'change role to X' and 'actually my role is X'. Returns (field, value) or (None, None)."""
    t = text.strip()
    m = _CORRECTION.match(t) or _NATURAL_CORRECTION.match(t)
    if not m:
        return None, None
    field = m.group(1).lower()
    field = "application" if field in ("application", "app") else \
        "justification" if field == "business justification" else field
    value = m.group(2).strip()
    if value.lower().startswith("to "):
        value = value[3:].strip()
    return field, (value.rstrip(".") or None)


def interpret_confirmation(text):
    """Return 'yes', 'no' or 'unclear' for a reply to the submit-for-approval question."""
    t = re.sub(r"[^a-z' ]", "", text.lower()).strip()
    first = t.split()[0] if t else ""
    if first in _YES or t.startswith("go ahead"):
        return "yes"
    if first in _NO:
        return "no"
    return "unclear"

