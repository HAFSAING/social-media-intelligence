
import logging
from datetime import datetime, timezone

from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ApiError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ES_URL = "http://localhost:9200"
KEYWORDS_INDEX = "social-media-keywords"

es = Elasticsearch(ES_URL, request_timeout=10)


def create_keywords_index():

    mapping = {
        "mappings": {
            "properties": {
                "keyword": {"type": "keyword"},
                "language": {"type": "keyword"},
                "sentiment": {"type": "keyword"},
                "tfidf_score": {"type": "float"},
                "analyzed_at": {"type": "date"}
            }
        }
    }

    try:
        if es.indices.exists(index=KEYWORDS_INDEX):
            logger.info("Keywords index already exists.")
            return True

        es.indices.create(index=KEYWORDS_INDEX, **mapping)
        logger.info("Keywords index created.")
        return True

    except ApiError as error:
        logger.error("Index creation failed: %s", error)
        return False


def save_keywords(results):

    if not create_keywords_index():
        return False

    analyzed_at = datetime.now(timezone.utc).isoformat()
    actions = []

    for (language, sentiment), keywords in results.items():

        for item in keywords:

            document = {
                "keyword": item["keyword"],
                "language": language,
                "sentiment": sentiment,
                "tfidf_score": item["score"],
                "analyzed_at": analyzed_at
            }

            actions.append(document)

    if not actions:
        logger.warning("No keywords to index.")
        return False

    try:
        for document in actions:
            es.index(
                index=KEYWORDS_INDEX,
                document=document
            )

        es.indices.refresh(index=KEYWORDS_INDEX)

        logger.info("Indexed %d keywords.", len(actions))
        return True

    except ApiError as error:
        logger.error("Keyword indexing failed: %s", error)
        return False


def close_keyword_connection():
    es.close()
