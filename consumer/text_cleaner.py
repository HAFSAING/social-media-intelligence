
import re
import html


def clean_text(text: str) -> str:
    """
    Clean a social media post before sentiment analysis.
    """

    if not isinstance(text, str):
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", "", text)

    # Remove invisible characters
    text = re.sub(r"[\u200b-\u200f\ufeff]", "", text)

    # Remove control characters
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", text)

    # Normalize multiple spaces and line breaks
    text = re.sub(r"\s+", " ", text)

    return text.strip()
