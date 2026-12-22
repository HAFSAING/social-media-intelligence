# Social Media Intelligence Platform

A real-time social media data engineering platform built with Python, Apache Kafka, Elasticsearch, Kibana, and NLP.

## Overview

This project collects real-time public posts from Bluesky, streams them through Apache Kafka, processes text using Python NLP techniques, and indexes the enriched data in Elasticsearch for real-time analysis and visualization in Kibana.

## Architecture

Bluesky Jetstream → Python Producer → Apache Kafka (KRaft) → Python Consumer → NLP Processing → Elasticsearch → Kibana Dashboard

## Technologies

- **Python:** Data ingestion and processing
- **Apache Kafka:** Real-time event streaming
- **KRaft:** Kafka cluster management without ZooKeeper
- **Elasticsearch:** Search and data indexing
- **Kibana:** Data visualization and dashboards
- **VADER Sentiment:** Sentiment analysis
- **Scikit-learn:** TF-IDF keyword extraction
- **Docker Compose:** Infrastructure deployment

## Main Features

- Real-time ingestion of public Bluesky posts.
- Kafka-based event streaming.
- Text cleaning and preprocessing.
- Sentiment classification: positive, negative, and neutral.
- TF-IDF keyword extraction by language and sentiment.
- Elasticsearch indexing and search.
- Interactive Kibana dashboard.

## Project Structure

```text
config/       Elasticsearch mappings
consumer/     Kafka consumer and processing
producer/     Bluesky ingestion and Kafka producer
nlp/          NLP and keyword extraction
scripts/      Utility and analysis scripts
shared/       Shared configuration and schemas
tests/        Automated tests
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/HAFSAING/social-media-intelligence.git
cd social-media-intelligence
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the infrastructure

```bash
docker compose up -d
```

### 5. Run the producer

```bash
python -m producer.bluesky_client
```

### 6. Run the consumer

In another terminal:

```bash
python -m consumer.kafka_consumer
```

### 7. Run keyword analysis

```bash
python -m scripts.analyze_keywords
```

## Access the Services

- Elasticsearch: http://localhost:9200
- Kibana: http://localhost:5601

## Dashboard

The Kibana dashboard provides insights into:
- Total posts collected
- Sentiment distribution
- Posts by language
- Sentiment trends over time
- Top authors
- Recent posts
- Keywords by sentiment using TF-IDF

## Disclaimer

This project uses publicly accessible Bluesky posts for educational and research purposes. Please respect the platform's terms of service and user privacy.
