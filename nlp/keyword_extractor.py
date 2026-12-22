
import re
from collections import defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction import text



FRENCH_STOP_WORDS = {
    "a", "à", "afin", "ai", "aie", "aient", "aies", "ait",
    "alors", "après", "as", "au", "aucun", "aucune",
    "aux", "avaient", "avais", "avait", "avec", "avoir",
    "avons", "ayant", "bien", "bon", "car", "ce", "ceci",
    "cela", "celle", "celles", "celui", "ces", "cet", "cette",
    "ceux", "chaque", "chez", "comme", "comment", "dans",
    "de", "debout", "dedans", "dehors", "depuis", "derrière",
    "des", "dessous", "dessus", "devant", "deux", "doit",
    "donc", "dont", "du", "elle", "elles", "en", "encore",
    "entre", "est", "et", "étaient", "étais", "était",
    "étant", "été", "être", "eu", "eue", "eues", "eus",
    "fait", "faites", "fois", "font", "hors", "ici", "il",
    "ils", "j", "je", "jusqu", "la", "là", "le", "les",
    "leur", "leurs", "lorsque", "lui", "ma", "mais", "me",
    "même", "mes", "mien", "mienne", "moins", "mon",
    "mot", "moi", "ne", "ni", "non", "nos", "notre",
    "nous", "on", "ont", "ou", "où", "par", "parce",
    "pas", "pendant", "peu", "peut", "plus", "plupart",
    "pour", "pourquoi", "qu", "quand", "que", "quel",
    "quelle", "quelles", "quels", "qui", "quoi", "sa",
    "sans", "se", "sera", "serai", "seraient", "serais",
    "serait", "seras", "serez", "serions", "serons",
    "seront", "ses", "si", "sien", "soi", "soient",
    "sois", "soit", "sommes", "son", "sont", "sous",
    "soyez", "suis", "sur", "ta", "te", "tes", "toi",
    "ton", "tous", "tout", "toute", "toutes", "très",
    "tu", "un", "une", "vos", "votre", "vous", "vu",
    "y", "ça", "cela", "déjà", "oui", "es"
}


CUSTOM_ENGLISH_STOP_WORDS = {
    "just", "like", "don", "didn", "doesn", "isn",
    "wasn", "weren", "wouldn", "couldn", "shouldn",
    "ve", "re", "ll", "im", "ive", "youre",
    "thats", "theres", "theyre", "know", "want"
}

ENGLISH_STOP_WORDS = (
    set(text.ENGLISH_STOP_WORDS)
    | CUSTOM_ENGLISH_STOP_WORDS
)

STOP_WORDS = {
    "en": list(ENGLISH_STOP_WORDS),
    "fr": list(text.ENGLISH_STOP_WORDS | FRENCH_STOP_WORDS)
}


def clean_text(value):
    """Remove URLs and normalize social media text."""

    value = value.lower()

    # Remove complete URLs
    value = re.sub(r"https?://\S+|www\.\S+", " ", value)

    # Remove domains and common social media URL fragments
    value = re.sub(
        r"\b[a-z0-9-]+\.(com|org|net|io|co|fr|social)\b",
        " ",
        value
    )

    # Remove punctuation and symbols
    value = re.sub(r"[^a-zA-ZÀ-ÿ0-9\s]", " ", value)

    # Remove extra spaces
    value = re.sub(r"\s+", " ", value).strip()

    return value


class KeywordExtractor:

    def __init__(self, top_n=10):
        self.top_n = top_n

    def extract_by_language_and_sentiment(self, posts):

        groups = defaultdict(list)

        for post in posts:

            value = post.get("text", "").strip()
            language = post.get("language", "").lower()
            sentiment = post.get("sentiment", "").upper()

            if value and language in STOP_WORDS and sentiment:
                groups[(language, sentiment)].append(value)

        results = {}

        for (language, sentiment), documents in groups.items():

            if len(documents) < 2:
                continue

            vectorizer = TfidfVectorizer(
                preprocessor=clean_text,
                stop_words=STOP_WORDS[language],
                max_features=10000,
                min_df=2,
                ngram_range=(1, 3),
                sublinear_tf=True,
                token_pattern=r"(?u)\b[a-zA-ZÀ-ÿ][a-zA-ZÀ-ÿ0-9]+\b"
            )

            try:
                matrix = vectorizer.fit_transform(documents)
            except ValueError:
                continue

            terms = vectorizer.get_feature_names_out()
            mean_scores = np.asarray(matrix.mean(axis=0)).flatten()

            top_indices = mean_scores.argsort()[::-1][:self.top_n]

            results[(language, sentiment)] = [
                {
                    "keyword": terms[index],
                    "score": round(float(mean_scores[index]), 4)
                }
                for index in top_indices
                if mean_scores[index] > 0
            ]

        return results
