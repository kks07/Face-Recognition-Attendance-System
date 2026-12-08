import os, pickle
from config import EMBEDDINGS_PATH

def load_all_embeddings():
    if not EMBEDDINGS_PATH.exists():
        return {}
    with open(EMBEDDINGS_PATH, "rb") as file:
        return pickle.load(file)

def save_all_embeddings(data):
    EMBEDDINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = EMBEDDINGS_PATH.with_name(EMBEDDINGS_PATH.name + ".tmp")
    with open(temp, "wb") as file:
        pickle.dump(data, file)
    os.replace(temp, EMBEDDINGS_PATH)      # safe: old file stays valid until the swap

def save_student_embedding(student_id, embedding):
    data = load_all_embeddings()
    data[student_id] = embedding
    save_all_embeddings(data)

def delete_student_embedding(student_id):
    data = load_all_embeddings()
    if data.pop(student_id, None) is not None:
        save_all_embeddings(data)