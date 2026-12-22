import time
from confluent_kafka.admin import (
    AdminClient,
    NewTopic
)

KAFKA_BOOTSTRAP = "kafka:29092"

admin = AdminClient({
    "bootstrap.servers": KAFKA_BOOTSTRAP
})

topics = [
    NewTopic(
        "posts-raw",
        num_partitions=3,
        replication_factor=1
    ),
    NewTopic(
        "posts-dlq",
        num_partitions=1,
        replication_factor=1
    )
]

while True:
    try:
        metadata = admin.list_topics(timeout=5)
        print("Kafka is ready!")
        break
    except Exception as error:
        print(f"Waiting for Kafka: {error}")
        time.sleep(5)

existing = set(metadata.topics.keys())

new_topics = [
    topic for topic in topics
    if topic.topic not in existing
]

if new_topics:
    futures = admin.create_topics(new_topics)

    for topic, future in futures.items():
        try:
            future.result()
            print(f"Topic created: {topic}")
        except Exception as error:
            print(f"Error creating {topic}: {error}")

print("Kafka initialization completed!")