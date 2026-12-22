
import json
import logging
from pathlib import Path

from elasticsearch import Elasticsearch
from elasticsearch.exceptions import (
    ConnectionError,
    ApiError
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ELASTICSEARCH_URL = "http://localhost:9200"
INDEX_NAME = "social-media-posts"

BASE_DIR = Path(__file__).resolve().parent.parent
MAPPING_FILE = BASE_DIR / "config" / "elasticsearch-mapping.json"

es_client = Elasticsearch(
    ELASTICSEARCH_URL,
    request_timeout=10
)


def check_connection():
    try:
        if es_client.ping():
            logger.info("Connected to Elasticsearch!")
            return True

        logger.error("Elasticsearch is not responding.")
        return False

    except ConnectionError as error:
        logger.error("Connection failed: %s", error)
        return False


def create_index():
    try:
        if es_client.indices.exists(index=INDEX_NAME):
            logger.info("Index '%s' already exists.", INDEX_NAME)
            return True

        with open(MAPPING_FILE, "r", encoding="utf-8") as file:
            mapping = json.load(file)

        es_client.indices.create(
            index=INDEX_NAME,
            **mapping
        )

        logger.info("Index '%s' created with mapping.", INDEX_NAME)
        return True

    except (ApiError, OSError, json.JSONDecodeError) as error:
        logger.error("Index creation failed: %s", error)
        return False


def index_post(post):
    try:
        post_id = post.get("post_id")

        if not post_id:
            logger.error("Missing post_id. Cannot index.")
            return False

        response = es_client.index(
            index=INDEX_NAME,
            id=post_id,
            document=post
        )

        logger.info(
            "Indexed post %s | Result: %s",
            post_id,
            response["result"]
        )

        return True

    except (ApiError, ConnectionError) as error:
        logger.error("Elasticsearch indexing failed: %s", error)
        return False


def close_connection():
    es_client.close()
    logger.info("Elasticsearch connection closed.")
