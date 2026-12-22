from consumer.text_cleaner import clean_text

text = "I LOVE Kafka!!!   Visit https://example.com 😊"

cleaned = clean_text(text)

print("Original:", text)
print("Cleaned:", cleaned)
