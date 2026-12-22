
import json
import logging
import signal

from confluent_kafka import Consumer, KafkaError

from consumer.text_cleaner import clean_text
from consumer.sentiment_analyzer import analyze_sentiment

from consumer.elasticsearch_client import (
    check_connection,
    create_index,
    index_post,
    close_connection
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# KAFKA CONFIGURATION
# ==========================================

KAFKA_CONFIG = {
    "bootstrap.servers": "localhost:9092",
    "group.id": "social-media-consumer-group",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False
}

TOPIC = "posts-raw"

consumer = Consumer(KAFKA_CONFIG)

running = True


# ==========================================
# GRACEFUL SHUTDOWN
# ==========================================

def stop_consumer(signum, frame):
    global running

    logger.info("Shutdown signal received...")
    running = False


# ==========================================
# POST PROCESSING
# ==========================================

def process_post(post):

    """
    Clean the post and analyze its sentiment.
    Return the enriched post.
    """

    original_text = post.get("text", "")

    # Step 1: Clean text
    cleaned_text = clean_text(original_text)

    # Step 2: Analyze sentiment
    sentiment_result = analyze_sentiment(cleaned_text)

    # Step 3: Enrich original post
    post["cleaned_text"] = cleaned_text

    post["sentiment"] = sentiment_result["sentiment"]

    post["sentiment_scores"] = {
        "positive": sentiment_result["positive"],
        "negative": sentiment_result["negative"],
        "neutral": sentiment_result["neutral"],
        "compound": sentiment_result["compound"]
    }

    # Display processing result
    print("\n" + "=" * 60)
    print("POST ID:", post.get("post_id"))
    print("AUTHOR:", post.get("author"))
    print("LANGUAGE:", post.get("language"))
    print("ORIGINAL TEXT:", original_text)
    print("CLEANED TEXT:", cleaned_text)
    print("SENTIMENT:", post["sentiment"])
    print("COMPOUND SCORE:", post["sentiment_scores"]["compound"])
    print("=" * 60)

    return post


# ==========================================
# KAFKA CONSUMER
# ==========================================

def consume_messages():

    global running

    try:

        # Check Elasticsearch connection
        if not check_connection():
            raise RuntimeError("Elasticsearch is unavailable.")

        # Create index if necessary
        if not create_index():
            raise RuntimeError("Elasticsearch index creation failed.")

        # Subscribe to Kafka topic
        consumer.subscribe([TOPIC])

        logger.info(f"Subscribed to topic: {TOPIC}")
        logger.info("Waiting for Kafka messages...")

        while running:

            message = consumer.poll(timeout=1.0)

            if message is None:
                continue

            # Handle Kafka errors
            if message.error():

                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue

                logger.error(f"Kafka error: {message.error()}")
                continue

            try:

                # Step 1: Deserialize Kafka message
                post = json.loads(
                    message.value().decode("utf-8")
                )

                # Step 2: Clean and analyze sentiment
                processed_post = process_post(post)

                # Step 3: Store enriched post in Elasticsearch
                if not index_post(processed_post):

                    logger.error(
                        "Elasticsearch indexing failed. "
                        "Stopping consumer without committing offset."
                    )

                    running = False
                    break

                # Step 4: Commit Kafka offset only after successful indexing
                consumer.commit(
                    message=message,
                    asynchronous=False
                )

                logger.info(
                    f"Successfully processed and indexed: "
                    f"{processed_post.get('post_id')} | "
                    f"Partition: {message.partition()} | "
                    f"Offset: {message.offset()}"
                )

            except (json.JSONDecodeError, UnicodeDecodeError) as error:

                logger.error(
                    f"Message deserialization error: {error}"
                )

                # Stop to avoid repeatedly skipping an invalid message
                running = False
                break

            except Exception:

                logger.exception(
                    "Unexpected error while processing message."
                )

                running = False
                break

    except Exception:

        logger.exception("Consumer initialization or execution failed.")

    finally:

        logger.info("Closing Kafka consumer...")

        consumer.close()

        logger.info("Kafka consumer closed.")

        close_connection()


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    signal.signal(signal.SIGINT, stop_consumer)
    signal.signal(signal.SIGTERM, stop_consumer)

    consume_messages()
