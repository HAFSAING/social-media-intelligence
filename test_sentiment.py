
from consumer.sentiment_analyzer import analyze_sentiment

texts = [
    "I absolutely love this technology!",
    "This is terrible. I hate it.",
    "Kafka is a distributed messaging platform.",
    "I am very happy today 😊",
    "I am disappointed and frustrated."
]

for text in texts:
    result = analyze_sentiment(text)

    print("\nText:", text)
    print("Sentiment:", result["sentiment"])
    print("Scores:", result)
