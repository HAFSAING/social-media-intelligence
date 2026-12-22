
from consumer.elasticsearch_client import (
    check_connection,
    create_index,
    index_post,
    close_connection
)

test_post = {
    "post_id": "test-post-001",
    "author": "test-user",
    "text": "I love learning Kafka and Elasticsearch!",
    "cleaned_text": "I love learning Kafka and Elasticsearch!",
    "language": "en",
    "sentiment": "POSITIVE",
    "sentiment_scores": {
        "positive": 0.6,
        "negative": 0.0,
        "neutral": 0.4,
        "compound": 0.85
    },
    "source": "bluesky"
}

try:
    # 1. Check Elasticsearch connection
    if not check_connection():
        raise RuntimeError("Elasticsearch is unavailable.")

    # 2. Create index
    if not create_index():
        raise RuntimeError("Index creation failed.")

    # 3. Insert test post
    if not index_post(test_post):
        raise RuntimeError("Post indexing failed.")

    print("\nSUCCESS: Post stored in Elasticsearch!")

finally:
    close_connection()
