
import re
import numpy as np

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    ENGLISH_STOP_WORDS
)


# French stopwords to complement sklearn's English list
FRENCH_STOP_WORDS = {
    "alors", "au", "aucuns", "aussi", "autre", "avant",
    "avec", "avoir", "bon", "car", "ce", "cela", "ces",
    "ceux", "chaque", "ci", "comme", "comment", "dans",
    "des", "du", "dedans", "dehors", "depuis", "devrait",
    "doit", "donc", "dos", "droite", "début", "elle",
    "elles", "en", "encore", "essai", "est", "et",
    "eu", "fait", "faites", "fois", "font", "hors",
    "ici", "il", "ils", "je", "juste", "la", "le",
    "les", "leur", "lui", "ma", "maintenant", "mais",
    "mes", "mine", "moins", "mon", "mot", "même",
    "ni", "nommés", "notre", "nous", "ou", "où",
    "par", "parce", "parole", "pas", "personnes",
    "peut", "peu", "pièce", "plupart", "pour", "pourquoi",
    "quand", "que", "quel", "quelle", "quelles",
    "quels", "qui", "sa", "sans", "ses", "seulement",
    "si", "sien", "son", "sont", "sous", "soyez",
    "sujet", "sur", "ta", "tandis", "tellement",
    "tels", "tes", "ton", "tous", "tout", "trop",
    "très", "tu", "valeur", "voie", "voient", "vont",
    "votre", "vous", "vu", "ça", "étaient", "état",
    "étions", "été", "être"
}

# Common English words and contractions
CUSTOM_STOP_WORDS = {
    "just", "like", "don", "didn", "doesn", "isn",
    "wasn", "weren", "wouldn", "couldn", "shouldn",
    "ve", "re", "ll", "im", "ive", "youre",
    "thats", "theres", "theyre", "amp"
}

STOP_WORDS = (
    set(ENGLISH_STOP_WORDS)
    | FRENCH_STOP_WORDS
    | CUSTOM_STOP_WORDS
)


def clean_for_tfidf(text):
    """Remove URLs, domains and unnecessary characters."""

    text = text.lower()

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Remove standalone domains and common URL fragments
    text = re.sub(
        r"\b[a-z0-9-]+\.(?:com|org|net|io|co|fr|social)\b",
        " ",
        text
    )

    # Remove HTML entities and punctuation
    text = re.sub(r"&\w+;", " ", text)
    text = re.sub(r"[^a-zA-ZÀ-ÿ0-9\s]", " ", text)

    # Normalize spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


class TfidfAnalyzer:

    def __init__(
        self,
        max_features=5000,
        min_df=2,
        ngram_range=(1, 2)
    ):
        self.vectorizer = TfidfVectorizer(
            preprocessor=clean_for_tfidf,
            stop_words=list(STOP_WORDS),
            max_features=max_features,
            min_df=min_df,
            ngram_range=ngram_range,
            sublinear_tf=True
        )

        self.tfidf_matrix = None
        self.terms = None

    def fit_transform(self, documents):

        if not documents:
            raise ValueError("Documents list cannot be empty.")

        self.tfidf_matrix = self.vectorizer.fit_transform(documents)
        self.terms = self.vectorizer.get_feature_names_out()

        return self.tfidf_matrix

    def get_top_keywords(self, document_index, top_n=10):

        if self.tfidf_matrix is None:
            raise RuntimeError("Run fit_transform() first.")

        scores = self.tfidf_matrix[document_index].toarray().flatten()
        top_indices = np.argsort(scores)[::-1][:top_n]

        return [
            {
                "keyword": self.terms[index],
                "score": float(scores[index])
            }
            for index in top_indices
            if scores[index] > 0
        ]

    def get_feature_names(self):

        if self.terms is None:
            raise RuntimeError("Run fit_transform() first.")

        return self.terms.tolist()
