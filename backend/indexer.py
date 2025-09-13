import re
from embeddings import embed_texts
from vectorstore import VectorStore
from config import CHUNK_SIZE

def chunk_text(text, size=CHUNK_SIZE):
    # simple sentence-based chunking by characters
    sentences = re.split(r'(?<=[.?!])\s+', text)
    chunks, cur = [], ""
    for s in sentences:
        if len(cur) + len(s) + 1 <= size:
            cur = (cur + " " + s).strip()
        else:
            if cur:
                chunks.append(cur)
            cur = s
    if cur:
        chunks.append(cur)
    return chunks

def index_handle(handle, posts):
    docs = []
    metas = []
    for p in posts:
        text = p.get("text","")
        if not text or len(text.strip())==0:
            continue
        cks = chunk_text(text)
        for c in cks:
            docs.append(c)
            metas.append({"handle": handle, "post_uri": p.get("uri"), "text": c, "timestamp": p.get("createdAt")})
    if not docs:
        return 0
    vecs = embed_texts(docs)
    vs = VectorStore(dim=vecs.shape[1])
    vs.add(vecs, metas)
    return len(docs)
