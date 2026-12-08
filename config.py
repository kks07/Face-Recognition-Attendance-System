from pathlib import Path
# Project Root
PROJECT_ROOT = Path(__file__).parent

# Folders
DATABASE_DIR = PROJECT_ROOT / "database"
EMBEDDINGS_DIR = PROJECT_ROOT / "embeddings"
# Files
DATABASE_PATH = DATABASE_DIR / "people.db"
EMBEDDINGS_PATH = EMBEDDINGS_DIR / "embeddings.pkl"
# Camera
CAMERA_ID = 0
# Image size --> size at which webcam captures
IMAGE_WIDTH = 640
IMAGE_HEIGHT = 480

# Registration
IMAGES_PER_PERSON = 10     # how many face samples are taken per student
CAPTURE_INTERVAL = 0.5     # seconds between two samples

# Face Detection
MODEL_NAME = "buffalo_sc"
DET_SIZE = (640, 640)  # Size at which InsightFace receives the image for detection

# Recognition
RECOGNITION_THRESHOLD = 0.45  # minimum cosine similarity to accept a match
REQUIRED_FRAMES = 5           # matching frames in a row before attendance is marked
RETRY_INTERVAL = 3            # seconds before saving attendance is tried again

# Removed students
RETENTION_DAYS = 7            # days a removed student's records are kept
