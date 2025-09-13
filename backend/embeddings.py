# backend/embeddings.py
# Compatibility shim for huggingface_hub cached_download -> hf_hub_download
try:
    import huggingface_hub as _hf_hub
except Exception:
    _hf_hub = None

if _hf_hub is not None:
    # If cached_download missing but hf_hub_download exists, alias it.
    if not hasattr(_hf_hub, "cached_download") and hasattr(_hf_hub, "hf_hub_download"):
        # alias the function (keeps signature as pass-through)
        _hf_hub.cached_download = _hf_hub.hf_hub_download

# Now import sentence-transformers safely
from sentence_transformers import SentenceTransformer
from config import EMBED_MODEL
import numpy as np

_model = None

def _load_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    return _model

def embed_texts(texts):
    """
    Return L2-normalized float32 embeddings for a list of texts.
    """
    model = _load_model()
    vecs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    norms = (vecs**2).sum(axis=1, keepdims=True) ** 0.5
    vecs = vecs / (norms + 1e-12)
    return vecs.astype('float32')
