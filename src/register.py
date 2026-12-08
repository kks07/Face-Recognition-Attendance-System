import re
import time

import cv2
import numpy as np

from config import (
    CAMERA_ID,
    IMAGE_WIDTH,
    IMAGE_HEIGHT,
    IMAGES_PER_PERSON,
    CAPTURE_INTERVAL,
)
from src.database import student_exists, add_student
from src.embedder import get_face_app, normalize_embedding
from src.embedding_store import save_student_embedding, delete_student_embedding

def get_student_details():
    """
    Get student information from the user.
    """
    while True:
        student_id = input("Enter Student ID: ").strip().upper()

        if student_id == "":
            print("Student ID cannot be empty.\n")
            continue

        if not re.fullmatch(r"[A-Z0-9_-]{3,20}", student_id):
            print("Invalid Student ID. Use 3-20 letters, numbers, hyphens or underscores.")
            continue

        if student_exists(student_id):
            print("Student ID already exists.\n")
            continue

        break  # If no error exist then break the loop and get next detail

    while True:
        name = input("Enter Student Name : ").strip()

        if name == "":
            print("Name cannot be empty.\n")
            continue
        break

    while True:
        department = input("Enter Department : ").strip()

        if department == "":
            print("Department cannot be empty.\n")
            continue
        break

    return student_id, name, department


def capture_face_embeddings():
    """
    Capture face samples from the webcam and return their embeddings.
    No photo is saved. Returns an empty list if capture fails or is cancelled.
    """
    camera = cv2.VideoCapture(CAMERA_ID)
    # Verify the camera
    if not camera.isOpened():
        print("Unable to access webcam.")
        camera.release()
        return []
    
    embeddings = []
    last_capture_time = time.time()

    try:
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, IMAGE_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, IMAGE_HEIGHT)

        # Initialize the Face Detector (loaded only once)
        app = get_face_app()
        while len(embeddings) < IMAGES_PER_PERSON:
            success, frame = camera.read()

            if success == False or frame is None:
                print("Unable to read webcam frame. Stopping capture.")
                break
            faces = app.get(frame)

            if len(faces) != 1:
                # If no face or more than 1 face
                cv2.putText(
                    frame,
                    "Exactly one face required",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

                cv2.imshow("Face Registration", frame)
                if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                    break

                continue

            face = faces[0]
            current_time = time.time()

            # Take a new sample every CAPTURE_INTERVAL seconds
            if current_time - last_capture_time >= CAPTURE_INTERVAL:

                embedding = normalize_embedding(face.embedding)

                if embedding is not None:
                    embeddings.append(embedding)
                    last_capture_time = current_time

            x1, y1, x2, y2 = face.bbox.astype(int)

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            cv2.putText(
                frame,
                f"Samples : {len(embeddings)}/{IMAGES_PER_PERSON}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.imshow("Face Registration", frame)

            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()

    if len(embeddings) != IMAGES_PER_PERSON:
        return []

    return embeddings


def register_student():
    student_id = None
    try:
        # Step 1: Get student details
        student_id, name, department = get_student_details()

        # Step 2: Ask student to get ready
        print("\nStudent details received.")
        print("Please get ready for face capture.")

        choice = input("Are you ready? (yes/no): ").strip().lower()

        if choice not in ("yes", "y"):
            print("Registration cancelled.")
            return False
        # Step 3: Capture face samples (embeddings only, no photos)
        embeddings = capture_face_embeddings()

        if not embeddings:
            print("Registration cancelled. Face capture incomplete.")
            return False

        # Step 4: Average the samples into one embedding and save it
        print("\nGenerating face embedding...")

        average = normalize_embedding(np.mean(embeddings, axis=0))

        if average is None:
            print("Registration failed. Embedding generation unsuccessful.")
            return False

        save_student_embedding(student_id, average)

        # Step 5: Add student to database (undo the embedding if it fails)
        if add_student(student_id, name, department) == False:
            delete_student_embedding(student_id)
            print("Error: Student could not be added to database.")
            return False

        print("\nStudent registered successfully!")
        print(f"Student ID: {student_id}")
        print(f"Name: {name}")
        print(f"Department: {department}")

        return True

    except Exception as error:
        print(f"Registration error: {error}")

        if student_id is not None:
            try:
                delete_student_embedding(student_id)

            except Exception as cleanup_error:
                print(f"Cleanup error: {cleanup_error}")
        return False
