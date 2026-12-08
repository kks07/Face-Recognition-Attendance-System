import sqlite3
from config import DATABASE_PATH
# -----------------------------
# Database Path
# -----------------------------
def create_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students(
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT,
                created_at TEXT,
                is_active INTEGER DEFAULT 1,
                departure_date TEXT
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                date TEXT,
                time TEXT,
                status TEXT
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_history(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_time TEXT NOT NULL
            )
        """)
        # An old database may already contain duplicate attendance rows.
        # Keep the first one, otherwise the unique index below cannot be created.
        cursor.execute("""
            DELETE FROM attendance
            WHERE id NOT IN (
                SELECT MIN(id)
                FROM attendance
                GROUP BY student_id, date
            )
        """)
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_student_attendance
            ON attendance(student_id, date)
        """)
        connection.commit()

    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()

def student_exists(student_id):
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT 1
            FROM students
            WHERE student_id = ?
            AND is_active = 1
            """,
            (student_id,)
        )

        result = cursor.fetchone()
        return result is not None
    finally:
        connection.close()
        
def add_student(student_id, name, department):
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        # Check whether the student already exists
        cursor.execute("""
            SELECT is_active
            FROM students
            WHERE student_id = ?
        """, (student_id,))

        student = cursor.fetchone()

        if student is not None:
            # Student is already active
            if student[0] == 1:
                return False

            # Student exists but is inactive: reactivate
            cursor.execute("""
                UPDATE students
                SET name = ?,
                    department = ?,
                    is_active = 1,
                    departure_date = NULL
                WHERE student_id = ?
            """, (name, department, student_id))

        else:
            # New student: insert record
            cursor.execute("""
                INSERT INTO students
                (student_id, name, department, created_at)
                VALUES (?, ?, ?, datetime('now', 'localtime'))
            """, (student_id, name, department))
        cursor.execute("""
            INSERT INTO student_history
            (student_id, event_type, event_time)
            VALUES (?, 'REGISTERED', datetime('now', 'localtime'))
        """, (student_id,))
        connection.commit()
        return True

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()
        
def get_active_student_ids():
    connection = None
    try:
        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE is_active = 1
        """)
        return {row[0] for row in cursor.fetchall()}

    finally:
        if connection:
            connection.close()