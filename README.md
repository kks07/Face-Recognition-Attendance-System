
# Face Recognition Attendance System

## About the Project

The Face Recognition Attendance System is a Python-based application developed to automate student attendance using facial recognition.

The system uses a webcam to capture face samples during student registration. It generates facial embeddings using the InsightFace library and stores them for future recognition. When a registered student appears in front of the webcam, the system identifies the student and marks their attendance automatically.

Student details and attendance records are maintained using an SQLite database.

## Features

- Student registration using student ID, name and department.
- Face sample collection through a webcam.
- Face embedding generation and storage.
- Real-time face recognition.
- Automatic attendance marking.
- Prevention of duplicate attendance for the same date.
- Student removal and re-registration.
- Temporary preservation of attendance history for 7 days.
- Automatic deletion of expired student records.

## Technologies Used

- Python
- OpenCV
- InsightFace
- NumPy
- ONNX Runtime
- SQLite

## System Requirements

- Windows 10/11 (tested environment)
- Python 3.11
- A working webcam

## Installation and Setup

First, download or clone the project repository and open the project folder.

Create a virtual environment using the following command:

    py -3.11 -m venv env

Activate the virtual environment:

    env\Scripts\activate

Install the required libraries:

    pip install -r requirements.txt

The InsightFace model may be downloaded automatically during its first initialization.

## Running the Application

After installing the dependencies, run the following command:

    python main.py

The application provides four options:

1. Register Student
2. Start Attendance
3. Remove Student
4. Exit

## How the System Works

During registration, the application collects ten face samples from the webcam. These samples are converted into numerical face embeddings. The average embedding is then normalized and saved for future recognition.

During attendance, the application captures webcam frames and compares detected faces with the stored embeddings using cosine similarity. When a registered student is recognized consistently, their attendance is marked in the database.

Each student can have only one attendance record per day.

When a student is removed, their account is deactivated and their face embedding is deleted. Their attendance and registration history are retained for 7 days. After the retention period, the expired records are permanently deleted when the application starts.

## Data Storage

The application uses SQLite to store student details, attendance records and registration history.

Face embeddings are stored separately in a Pickle file.

The application does not save the photographs captured during registration. It stores only the generated face embeddings.

The database and embedding files are maintained locally on the system.

## Configuration

The main application settings can be modified in the config.py file.

These include camera settings, image dimensions, the number of face samples collected during registration, recognition threshold, required recognition frames and student data retention period.

## Resetting the Application

To remove all registered student data, attendance records, history and stored embeddings, run:

    python reset_database.py

The application asks for confirmation before performing the reset.

## Limitations

This project is developed as an academic prototype. Recognition performance may vary depending on lighting conditions, camera quality, facial angle and other environmental factors.

The recognition threshold should be tested under different conditions before using the system in an actual attendance environment.
