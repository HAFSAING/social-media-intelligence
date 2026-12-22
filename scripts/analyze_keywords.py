
import logging

from elasticsearch.helpers import scan

from consumer.elasticsearch_client import es_client, INDEX_NAME
from consumer.keyword_elasticsearch import (
    save_keywords,
    close_keyword_connection
)
from nlp.keyword_extractor import KeywordExtractor


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_posts():
    """Retrieve posts from Elasticsearch."""

    query = {
        "_source": ["cleaned_text", "sentiment", "language"],
        "query": {
            "match_all": {}
        }
    }

    posts = []

    for hit in scan(
        es_client,
        index=INDEX_NAME,
        query=query,
        size=500
    ):
        source = hit["_source"]

        text = source.get("cleaned_text", "").strip()
        sentiment = source.get("sentiment", "").upper()
        language = source.get("language", "").lower()

        if text and sentiment and language:
            posts.append({
                "text": text,
                "sentiment": sentiment,
                "language": language
            })

    logger.info("Retrieved %d posts", len(posts))

    return posts


def display_results(results):
    """Display extracted keywords."""

    for (language, sentiment), keywords in results.items():

        print("\n" + "=" * 55)
        print(f"LANGUAGE: {language.upper()} | SENTIMENT: {sentiment}")
        print("=" * 55)

        for position, item in enumerate(keywords, start=1):
            print(
                f"{position:2}. "
                f"{item['keyword']:<25} "
                f"Score: {item['score']:.4f}"
            )


def main():
    """Execute the complete TF-IDF analysis pipeline."""

    posts = fetch_posts()

    if len(posts) < 2:
        logger.warning("Not enough posts for TF-IDF analysis.")
        return

    extractor = KeywordExtractor(top_n=10)

    # Step 1: Extract keywords
    results = extractor.extract_by_language_and_sentiment(posts)

    if not results:
        logger.warning("No keywords extracted.")
        return

    # Step 2: Display results
    display_results(results)

    # Step 3: Save keywords in Elasticsearch
    success = save_keywords(results)

    if success:
        logger.info("TF-IDF analysis completed successfully.")
    else:
        logger.error("Failed to save keywords in Elasticsearch.")


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user.")

    except Exception:
        logger.exception("Unexpected error during TF-IDF analysis.")

    finally:
        es_client.close()
        close_keyword_connection()
