import numpy as np
from insightface.app import FaceAnalysis
from config import MODEL_NAME, DET_SIZE


def normalize_embedding(embedding):
    """
    Normalize a valid face embedding to unit length.
    """

    try:
        embedding = np.asarray(embedding, dtype=np.float32)
    except (TypeError, ValueError, OverflowError):
        return None

    # Check embedding shape and values
    if embedding.ndim != 1 or embedding.size == 0:
        return None

    if not np.all(np.isfinite(embedding)):
        return None

    # Calculate embedding length
    norm = np.linalg.norm(embedding)

    if not np.isfinite(norm) or norm <= 1e-12:
        return None

    # Normalize embedding
    normalized_embedding = embedding / norm

    if not np.all(np.isfinite(normalized_embedding)):
        return None

    return normalized_embedding

# The face model is loaded only once, the first time it is needed.
_app = None

def get_face_app():
    global _app

    if _app is None:
        _app = FaceAnalysis(name=MODEL_NAME)
        _app.prepare(ctx_id=-1, det_size=DET_SIZE)

    return _app
