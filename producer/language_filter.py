import re
from langdetect import detect_langs, LangDetectException

SUPPORTED_LANGUAGES = {"fr", "en"}

# Scripts que nous ne voulons pas analyser
NON_LATIN_PATTERN = re.compile(
    r"[\u0600-\u06FF"   # Arabic
    r"\u0750-\u077F"
    r"\u0400-\u04FF"    # Cyrillic
    r"\u3040-\u30FF"    # Japanese
    r"\u4E00-\u9FFF"    # Chinese
    r"\uAC00-\uD7AF"    # Korean
    r"\u0900-\u097F"    # Devanagari
    r"\u0E00-\u0E7F]"   # Thai
)


def detect_language(text: str, declared_languages=None):

    if not text or len(text.strip()) < 20:
        return None

    # Prefer Bluesky language metadata
    if declared_languages:
        languages = {
            lang.lower().split("-")[0]
            for lang in declared_languages
        }

        return next(
            (lang for lang in languages
             if lang in SUPPORTED_LANGUAGES),
            None
        )

    # Reject unsupported writing systems
    if NON_LATIN_PATTERN.search(text):
        return None

    try:
        predictions = detect_langs(text)

        if not predictions:
            return None

        best = predictions[0]

        if best.lang in SUPPORTED_LANGUAGES and best.prob >= 0.90:
            return best.lang

    except LangDetectException:
        return None

    return None