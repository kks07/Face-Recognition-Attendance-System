import sqlite3
from datetime import date, timedelta

from config import DATABASE_PATH, RETENTION_DAYS
from src.embedding_store import delete_student_embedding


def remove_student(student_id):
    """
    Mark a student inactive and immediately delete the face embedding.
    Preserve attendance history for RETENTION_DAYS days.
    """
    connection = None
    try:
        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        cursor.execute("""
            SELECT is_active
            FROM students
            WHERE student_id = ?
        """, (student_id,))

        student = cursor.fetchone()

        if student is None:
            print("Student not found.")
            return False

        if student[0] == 0:
            print("Student is already inactive.")
            return False
        departure_date = date.today().isoformat()

        # Mark student inactive
        cursor.execute("""
            UPDATE students
            SET is_active = 0,
                departure_date = ?
            WHERE student_id = ?
        """, (departure_date, student_id))
        cursor.execute("""
            INSERT INTO student_history
            (student_id, event_type, event_time)
            VALUES (?, 'REMOVED', datetime('now', 'localtime'))
        """, (student_id,))
        connection.commit()

        # Delete student's face embedding
        delete_student_embedding(student_id)

        print(f"Student {student_id} has been removed.")
        print("Face embedding deleted.")
        print(f"Attendance history will be retained for {RETENTION_DAYS} days.")

        return True

    except Exception as error:
        print(f"Removal error: {error}")
        print("Check the student's inactive status and remaining face data.")

        return False

    finally:
        if connection:
            connection.close()


def cleanup_removed_students():
    """
    Permanently delete inactive students and their attendance
    history after RETENTION_DAYS days.
    """
    connection = None
    try:
        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        cutoff_date = (
            date.today() - timedelta(days=RETENTION_DAYS)
        ).isoformat()

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE is_active = 0
            AND departure_date < ?
        """, (cutoff_date,))

        expired_students = [
            row[0] for row in cursor.fetchall()
        ]

        if not expired_students:
            return

        # Remove any leftover embeddings
        for student_id in expired_students:
            delete_student_embedding(student_id)

        # Remove attendance history and student records
        for student_id in expired_students:
            cursor.execute("""
                DELETE FROM attendance
                WHERE student_id = ?
            """, (student_id,))
            cursor.execute("""
                DELETE FROM student_history
                WHERE student_id = ?
            """, (student_id,))
            cursor.execute("""
                DELETE FROM students
                WHERE student_id = ?
            """, (student_id,))

        connection.commit()

        print(
            f"Permanently deleted {len(expired_students)} expired student record(s)."
        )

    except Exception as error:
        if connection:
            connection.rollback()
        print(f"Cleanup error: {error}")

    finally:
        if connection:
            connection.close()
