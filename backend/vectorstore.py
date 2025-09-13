import faiss, numpy as np, os, json
from config import FAISS_INDEX_PATH, DATA_DIR
import sqlite3

META_DB = os.path.join(DATA_DIR, "docs_meta.db")
os.makedirs(DATA_DIR, exist_ok=True)

class VectorStore:
    def __init__(self, dim):
        self.dim = dim
        if os.path.exists(FAISS_INDEX_PATH):
            self.index = faiss.read_index(FAISS_INDEX_PATH)
        else:
            # use inner product (dot) with normalized vectors -> cosine
            self.index = faiss.IndexFlatIP(dim)
        # sqlite to store metadata
        self.conn = sqlite3.connect(META_DB, check_same_thread=False)
        self._ensure_table()

    def _ensure_table(self):
        c = self.conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS docs (id INTEGER PRIMARY KEY, handle TEXT, post_uri TEXT, text TEXT, timestamp TEXT)''')
        self.conn.commit()

    def add(self, embeddings: np.ndarray, metadatas: list):
        # embeddings shape: (n, dim)
        n = embeddings.shape[0]
        # append to index (note: faiss indexes start at 0)
        self.index.add(embeddings.astype('float32'))
        # store metadata with ids equal to current index positions (1-based)
        c = self.conn.cursor()
        # find current max id
        c.execute("SELECT MAX(id) FROM docs")
        r = c.fetchone()[0] or 0
        base = r
        for i, m in enumerate(metadatas):
            cid = base + i + 1
            c.execute("INSERT INTO docs (id, handle, post_uri, text, timestamp) VALUES (?, ?, ?, ?, ?)",
                      (cid, m.get('handle'), m.get('post_uri'), m.get('text'), m.get('timestamp')))
        self.conn.commit()
        self.save()

    def search(self, qvec: np.ndarray, top_k=6):
        if self.index.ntotal == 0:
            return []
        faiss.normalize_L2(qvec)
        D, I = self.index.search(qvec.astype('float32'), top_k)
        results = []
        for idx in I[0]:
            if idx < 0:
                continue
            doc_id = idx + 1  # mapping
            c = self.conn.cursor()
            c.execute("SELECT handle, post_uri, text, timestamp FROM docs WHERE id=?", (doc_id,))
            r = c.fetchone()
            if r:
                results.append({"handle": r[0], "post_uri": r[1], "text": r[2], "timestamp": r[3]})
        return results

    def save(self):
        faiss.write_index(self.index, FAISS_INDEX_PATH)
