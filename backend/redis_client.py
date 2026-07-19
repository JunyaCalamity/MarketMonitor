import json

import redis

from config import REDIS_URL


redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True
)


def get_json(key: str):

    data = redis_client.get(key)

    if data is None:
        return None

    return json.loads(data)


def set_json(key: str, value):

    redis_client.set(
        key,
        json.dumps(
            value,
            ensure_ascii=False
        )
    )