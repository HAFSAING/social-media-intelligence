
import asyncio
import json
import logging
from urllib.request import Request, urlopen
from urllib.parse import urlencode

import websockets

from producer.language_filter import detect_language
from producer.kafka_producer import send_post, close_producer


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


JETSTREAM_URL = (
    "wss://jetstream.us-east.bsky.network"
    "/xrpc/network.bsky.jetstream.subscribeEvents"
    "?collections=app.bsky.feed.post&kinds=commit"
)

PROFILE_URL = "https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile"

# Cache DID -> Bluesky handle
author_cache = {}


def fetch_author_handle(did):
    """
    Resolve a Bluesky DID into its public handle.
    """

    try:
        params = urlencode({"actor": did})
        url = f"{PROFILE_URL}?{params}"

        request = Request(
            url,
            headers={"User-Agent": "SocialMediaIntelligence/1.0"}
        )

        with urlopen(request, timeout=5) as response:
            profile = json.loads(response.read().decode("utf-8"))

        return profile.get("handle", did)

    except Exception as error:
        logger.warning(
            f"Could not resolve author {did}: {error}"
        )
        return did


async def get_author_handle(did):
    """
    Return cached handle or resolve it asynchronously.
    """

    if did not in author_cache:
        handle = await asyncio.to_thread(
            fetch_author_handle,
            did
        )

        author_cache[did] = handle

        logger.info(
            f"Author resolved: {did} -> @{handle}"
        )

    return author_cache[did]


async def collect_posts():

    logger.info("Connecting to Bluesky Jetstream...")

    while True:

        try:

            async with websockets.connect(
                JETSTREAM_URL,
                subprotocols=["xrpc.v1.json"],
                ping_interval=20,
                ping_timeout=20,
                max_size=2**20
            ) as websocket:

                logger.info("Connected to Bluesky Jetstream!")

                async for raw_message in websocket:

                    try:

                        message = json.loads(raw_message)

                        event = message.get("payload", {})

                        if not event:
                            continue

                        if event.get("operation") not in (
                            "create",
                            "update"
                        ):
                            continue

                        record = event.get("record", {})

                        text = record.get("text", "").strip()

                        if not text:
                            continue

                        declared_languages = record.get("langs", [])

                        language = detect_language(
                            text,
                            declared_languages
                        )

                        if language is None:
                            continue

                        did = event["did"]

                        # Resolve author handle
                        author_handle = await get_author_handle(did)

                        post = {
                            "post_id": (
                                f"at://{did}/"
                                f"{event['collection']}/"
                                f"{event['rkey']}"
                            ),

                            "author": did,
                            "author_handle": author_handle,

                            "text": text,
                            "language": language,
                            "created_at": record.get("createdAt"),
                            "source": "bluesky",
                            "operation": event["operation"]
                        }

                        send_post(post)

                        logger.info(
                            f"Post collected | "
                            f"Author: @{author_handle} | "
                            f"Language: {language} | "
                            f"Text: {text[:80]}"
                        )

                    except (json.JSONDecodeError, KeyError) as error:

                        logger.warning(
                            f"Invalid event: {error}"
                        )

        except asyncio.CancelledError:
            raise

        except Exception as error:

            logger.error(
                f"Jetstream connection error: {error}"
            )

            logger.info("Reconnecting in 5 seconds...")

            await asyncio.sleep(5)


if __name__ == "__main__":

    try:
        asyncio.run(collect_posts())

    except KeyboardInterrupt:
        logger.info("Stopping Bluesky Producer...")

    finally:
        close_producer()
