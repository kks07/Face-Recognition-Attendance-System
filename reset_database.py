import sqlite3

from config import DATABASE_PATH
from src.database import create_database
from src.embedding_store import save_all_embeddings

def reset_project_data():
    confirm = input(
        "This will permanently delete all student data. Continue? (yes/no): "
    ).strip().lower()

    if confirm not in ("yes", "y"):
        print("Reset cancelled.")
        return

    # Ensure all database tables exist before resetting
    create_database()

    # Clear database records
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("DELETE FROM attendance")
        cursor.execute("DELETE FROM student_history")
        cursor.execute("DELETE FROM students")

        # Reset auto-increment counters
        cursor.execute("""
            DELETE FROM sqlite_sequence
            WHERE name IN ('attendance', 'student_history')
        """)

        connection.commit()
    finally:
        connection.close()

    # Clear embeddings
    save_all_embeddings({})
    print("\nAll student data has been cleared successfully.")

if __name__ == "__main__":
    reset_project_data()
