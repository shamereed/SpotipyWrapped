
import json
import os

import redis
from cryptography.fernet import Fernet
from spotipy.cache_handler import CacheHandler


class SecureRedisCacheHandler(CacheHandler):

    def __init__(self, user_id):
        self.redis = redis.from_url(
            os.environ["REDIS_URL"]
        )

        self.cipher = Fernet(
            os.environ["TOKEN_ENCRYPTION_KEY"].encode()
        )

        self.key = f"spotify:token:{user_id}"

    def get_cached_token(self):
        encrypted = self.redis.get(self.key)

        if not encrypted:
            return None

        try:
            decrypted = self.cipher.decrypt(encrypted)
            return json.loads(decrypted)
        except Exception:
            return None

    def save_token_to_cache(self, token_info):
        serialized = json.dumps(token_info).encode()

        encrypted = self.cipher.encrypt(serialized)

        # Keep token records for up to 90 days.
        self.redis.set(
            self.key,
            encrypted,
            ex=60 * 60 * 24 * 90
        )
