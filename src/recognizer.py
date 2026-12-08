import time
import cv2
import numpy as np

from config import (
    CAMERA_ID,
    RECOGNITION_THRESHOLD,
    REQUIRED_FRAMES,
    RETRY_INTERVAL,
)
from src.attendance import mark_attendance
from src.database import get_active_student_ids
from src.embedder import get_face_app, normalize_embedding
from src.embedding_store import load_all_embeddings

def load_embeddings():
    """
    Load embeddings of ACTIVE students only.
    Each embedding is checked and normalized here, once,
    so the webcam loop does not have to repeat it for every frame.
    """
    all_embeddings = load_all_embeddings()

    if not all_embeddings:
        print("Embeddings file not found or empty.")
        return {}

    active_student_ids = get_active_student_ids()
    student_embeddings = {}

    for student_id, embedding in all_embeddings.items():
        if student_id not in active_student_ids:
            continue

        embedding = np.asarray(embedding, dtype=np.float32)

        if embedding.ndim != 1 or not np.all(np.isfinite(embedding)):
            continue

        embedding = normalize_embedding(embedding)

        if embedding is not None:
            student_embeddings[student_id] = embedding

    print(
        f"Loaded embeddings for "
        f"{len(student_embeddings)} active students."
    )
    return student_embeddings


def recognize_face(face, student_ids, embedding_matrix,
                   threshold=RECOGNITION_THRESHOLD):
    """
    Compare a detected face with all registered students at once.

    student_ids      = list of student IDs
    embedding_matrix = one row per student (same order as student_ids)
    """
    query_embedding = np.asarray(face.embedding, dtype=np.float32)

    if query_embedding.ndim != 1 or not np.all(np.isfinite(query_embedding)):
        return None, -1.0

    query_embedding = normalize_embedding(query_embedding)

    if query_embedding is None:
        return None, -1.0

    # Cosine similarity with every student in one step
    similarities = embedding_matrix @ query_embedding
    best_index = int(np.argmax(similarities))
    best_similarity = float(similarities[best_index])

    if best_similarity >= threshold:
        return student_ids[best_index], best_similarity

    return None, best_similarity


def recognize_from_webcam(student_embeddings):
    """
    Recognize multiple students independently.
    Mark attendance after REQUIRED_FRAMES consecutive recognized frames.
    """
    camera = cv2.VideoCapture(CAMERA_ID)
    if not camera.isOpened():
        print("Unable to access webcam.")
        camera.release()
        return

    try:
        app = get_face_app()

        # Prepare the stored embeddings once, not for every frame
        student_ids = list(student_embeddings.keys())
        embedding_matrix = np.stack([student_embeddings[s] for s in student_ids])

        print("Attendance system started. Press Q to quit.")
        processed_students = set()
        recognition_counts = {}
        last_attempt_time = {}

        while True:
            success, frame = camera.read()

            if not success or frame is None:
                print("Unable to read webcam frame.")
                break

            faces = app.get(frame)
            # Students recognized in this frame
            seen_this_frame = set()
            # Avoid counting the same student twice in one frame
            counted_this_frame = set()

            for face in faces:
                student_id, similarity = recognize_face(
                    face,
                    student_ids,
                    embedding_matrix
                )
                x1, y1, x2, y2 = map(int, face.bbox)

                if student_id:
                    seen_this_frame.add(student_id)
                    if student_id in processed_students:
                        label = f"{student_id}: Attendance Checked"

                    else:
                        if student_id not in counted_this_frame:
                            recognition_counts[student_id] = (
                                recognition_counts.get(student_id, 0) + 1
                            )
                            counted_this_frame.add(student_id)
                        count = recognition_counts[student_id]

                        if count >= REQUIRED_FRAMES:
                            current_time = time.monotonic()
                            last_attempt = last_attempt_time.get(student_id)

                            if (
                                last_attempt is None
                                or current_time - last_attempt >= RETRY_INTERVAL
                            ):
                                last_attempt_time[student_id] = current_time

                                if mark_attendance(student_id):
                                    processed_students.add(student_id)

                            if student_id in processed_students:
                                label = f"{student_id}: Attendance Verified"

                            else:
                                label = f"{student_id}: Attendance Saving - Retrying"

                        else:
                            label = (
                                f"{student_id}: Verifying "
                                f"{count}/{REQUIRED_FRAMES}"
                            )
                    color = (0, 255, 0) #For recognized

                else:
                    label = f"Unknown: {similarity:.2f}"
                    color = (0, 0, 255) #For unknown

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    label,
                    (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

            # Reset the counter if a student wasn't recognized
            # in the current frame.
            for student_id in recognition_counts:
                if student_id not in seen_this_frame:
                    recognition_counts[student_id] = 0

            cv2.imshow("Face Recognition Attendance", frame)

            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
