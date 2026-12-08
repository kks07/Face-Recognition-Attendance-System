import sqlite3
from datetime import datetime
from config import DATABASE_PATH

def mark_attendance(student_id):
    """
    Mark attendance for a student.
    A student can have only one attendance record per day.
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

        if student is None or student[0] == 0:
            print("Student is inactive or not registered.")
            return False
        # Get current date and time
        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M:%S")

        # Check whether attendance is already marked today
        cursor.execute("""
            SELECT id FROM attendance
            WHERE student_id = ? AND date = ?
        """, (student_id, current_date))

        existing_record = cursor.fetchone()

        if existing_record:
            print(f"Attendance already marked for {student_id} today.")
            return True

        # Insert attendance record
        cursor.execute("""
            INSERT INTO attendance (student_id, date, time, status)
            VALUES (?, ?, ?, ?)
        """, (student_id, current_date, current_time, "Present"))

        connection.commit()

        print(f"Attendance marked successfully for {student_id}.")
        return True

    except sqlite3.Error as error:
        if connection:
            connection.rollback()

        print(f"Database error: {error}")
        return False

    finally:
        if connection:
            connection.close()
