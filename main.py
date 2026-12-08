from src.database import create_database
from src.register import register_student
from src.recognizer import load_embeddings, recognize_from_webcam
from src.student_management import (
    remove_student,
    cleanup_removed_students
)

def start_attendance():
    # Load registered student embeddings
    student_embeddings = load_embeddings()

    if not student_embeddings:
        print("No registered student embeddings found.")
        return
    # Start webcam recognition
    recognize_from_webcam(student_embeddings)

def main():
    # Initialize database
    create_database()
    cleanup_removed_students()

    while True:
        print("\n===== FACE RECOGNITION ATTENDANCE SYSTEM =====")
        print("1. Register Student")
        print("2. Start Attendance")
        print("3. Remove Student")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_student()
        elif choice == "2":
            start_attendance()
        elif choice == "3":
            student_id = input("Enter Student ID to remove: ").strip().upper()
            confirmation = input(
                f"Are you sure you want to remove {student_id}? (yes/no): ").strip().lower()
            if confirmation in ("yes", "y"):
                remove_student(student_id)
            else:
                print("Removal cancelled.")

        elif choice == "4":
            print("Exiting application.")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
