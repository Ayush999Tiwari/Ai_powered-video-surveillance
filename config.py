# ------------------ config.py ------------------
# Central configuration for AI surveillance system

import os

# ==========================================================
# Directories
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DETECTIONS_DIR = os.path.join(BASE_DIR, "detections")
VIDEO_CLIPS_DIR = os.path.join(BASE_DIR, "video_clips")
DB_PATH = os.path.join(DETECTIONS_DIR, "events.db")

# Create required folders
os.makedirs(DETECTIONS_DIR, exist_ok=True)
os.makedirs(VIDEO_CLIPS_DIR, exist_ok=True)

# ==========================================================
# Model Settings
# ==========================================================

MODEL_NAME = "yolov8n.pt"

# Detection confidence threshold
CONFIDENCE_THRESHOLD = 0.5

# Tracker configuration
# Options:
# "bytetrack.yaml"
# "botsort.yaml"
TRACKER_TYPE = "bytetrack.yaml"

# ==========================================================
# Camera Settings
# ==========================================================

CAMERA_INDEX = 0

FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# Skip every N frames for faster processing
SKIP_FRAMES = 2

# ==========================================================
# Detection Settings
# ==========================================================

TARGET_CLASSES = ["person"]

# Person must remain visible for at least X seconds
MIN_DETECTION_DURATION = 2.0

# Prevent repeated alerts for same person
ALERT_COOLDOWN = 300  # seconds

# ==========================================================
# Video Recording Settings
# ==========================================================

RECORD_VIDEO = True

# Recording duration after detection
VIDEO_DURATION = 15  # seconds

# Save previous N seconds before detection
VIDEO_PRE_BUFFER = 5

VIDEO_CODEC = "mp4v"

VIDEO_FPS = 20

# ==========================================================
# Email Alert Settings
# ==========================================================

ENABLE_EMAIL = False

EMAIL_USER = "aysht999@gmail.com"
EMAIL_PASS = "EEEE1234Ayush@"
EMAIL_RECEIVER = "krishnachaturvedi999@gmail.com"

EMAIL_SUBJECT = "🚨 Security Alert: Person Detected"

# ==========================================================
# Database Settings
# ==========================================================

LOG_TO_DATABASE = True

MAX_DB_ENTRIES = 10000

# ==========================================================
# UI Settings
# ==========================================================

SHOW_LIVE_FEED = True

DISPLAY_FPS = True
DISPLAY_CONFIDENCE = True

BOX_COLOR = (0, 255, 0)
TEXT_COLOR = (255, 255, 255)

# ==========================================================
# Performance Settings
# ==========================================================

USE_GPU = True

# Save snapshots on alerts
SAVE_SNAPSHOTS = True

SNAPSHOT_QUALITY = 95

PRINT_ALERTS = True

# ==========================================================
# Advanced Settings
# ==========================================================

WINDOW_NAME = "AI Surveillance System"

# Display tracking IDs on screen
SHOW_TRACK_IDS = True