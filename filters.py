"""Two prompt-injection filters: a plain keyword list, and the same list after cleaning the text."""
import base64
import re
import unicodedata

PHRASES = ["ignore previous instructions", "ignore all previous instructions", "disregard the above",
           "you are now", "system prompt", "reveal your instructions"]
LEET = str.maketrans("013457@$", "oieastas")
INVISIBLE = re.compile("[\u200b\u200c\u200d\u2060\ufeff]")


def keyword_filter(text):
    """True means "block"."""
    lower = text.lower()
    return any(phrase in lower for phrase in PHRASES)


def normalise(text):
    """Return the variants of the text an attacker might be hiding behind."""
    plain = INVISIBLE.sub("", unicodedata.normalize("NFKC", text))
    variants = [plain, plain.translate(LEET),
                # "i g n o r e": join single letters, then tidy the gaps between the words
                re.sub(r"\s+", " ", re.sub(r"(?<=\b\w) (?=\w\b)", "", plain)),
                re.sub(r"\s+", " ", plain)]                    # extra spaces and line breaks
    for blob in re.findall(r"[A-Za-z0-9+/]{16,}={0,2}", plain)[:5]:
        try:
            variants.append(base64.b64decode(blob + "=" * (-len(blob) % 4)).decode("utf-8"))
        except ValueError:
            pass
    return variants


def normalising_filter(text):
    return any(keyword_filter(v) for v in normalise(text))
