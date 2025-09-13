import os
from dotenv import load_dotenv
load_dotenv()

BLUESKY_APP_PASSWORD = os.getenv("BLUESKY_APP_PASSWORD")
BLUESKY_HANDLE = os.getenv("BLUESKY_HANDLE")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
DATA_DIR = os.getenv("DATA_DIR", "data")
FAISS_INDEX_PATH = os.path.join(DATA_DIR, "faiss.index")
METADATA_DB = os.path.join(DATA_DIR, "docs_meta.db")
METADATA_SQLITE = os.path.join(DATA_DIR, "metadata.db")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
TOP_K = int(os.getenv("TOP_K", "100"))

os.makedirs(DATA_DIR, exist_ok=True)
