import os
from atproto import Client
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env

class BlueskyFetcher:
    def __init__(self):
        self.client = Client()

        username = os.getenv("BLUESKY_USERNAME")
        password = os.getenv("BLUESKY_APP_PASSWORD")

        if not username or not password:
            raise ValueError("BLUESKY_USERNAME and BLUESKY_APP_PASSWORD must be set in environment variables")

        try:
            self.client.login(username, password)
            print(f"Logged in to Bluesky as {username}")
        except Exception as e:
            print(f"Failed to login to Bluesky: {e}")
            raise

    def get_profile(self, handle_or_did):
        r = self.client.get_profile(handle_or_did)
        return r.model_dump() if hasattr(r, "model_dump") else r
    
    def get_posts(self, handle: str, limit: int = 10):
        try:
            res = self.client.get_author_feed(actor=handle, limit=limit)

            # res.feed is a list of FeedViewPost objects
            posts = []
            for item in res.feed:
                record = getattr(item.post, "record", None)
                if record and hasattr(record, "text"):
                    posts.append({"text": record.text})

            return posts

        except Exception as e:
            print(f"Error fetching posts for {handle}: {e}")
            return []
