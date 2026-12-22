import json
import logging

from confluent_kafka import Producer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KAFKA_CONFIG = {
    "bootstrap.servers": "localhost:9092",
    "client.id": "bluesky-python-producer"
}

TOPIC = "posts-raw"

producer = Producer(KAFKA_CONFIG)


def delivery_report(error, message):
    if error:
        logger.error(f"Delivery failed: {error}")
    else:
        logger.info(
            f"Delivered to {message.topic()} "
            f"[partition {message.partition()}]"
        )


def send_post(post):
    try:
        producer.produce(
            topic=TOPIC,
            key=post["post_id"],
            value=json.dumps(post, ensure_ascii=False),
            callback=delivery_report
        )

        producer.poll(0)

    except Exception as error:
        logger.error(f"Kafka producer error: {error}")


def close_producer():
    logger.info("Flushing Kafka producer...")
    producer.flush()