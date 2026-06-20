# ------------------ utils.py ------------------
# Utility functions for AI surveillance system

import cv2
import sqlite3
import yagmail
import time
from collections import deque, defaultdict
from datetime import datetime
import config

class DatabaseManager:
    """Manage SQLite database operations"""
    
    def __init__(self):
        self.conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            filename TEXT,
            person_id INTEGER,
            confidence REAL,
            duration REAL,
            video_clip TEXT
        )
        ''')
        self.conn.commit()
    
    def log_event(self, person_id, filename, confidence, duration=0, video_clip=None):
        """Log a detection event"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute(
            """INSERT INTO events (timestamp, filename, person_id, confidence, duration, video_clip) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            (timestamp, filename, person_id, confidence, duration, video_clip)
        )
        self.conn.commit()
        self._cleanup_old_entries()
    
    def _cleanup_old_entries(self):
        """Remove old entries if database exceeds max size"""
        self.cursor.execute("SELECT COUNT(*) FROM events")
        count = self.cursor.fetchone()[0]
        
        if count > config.MAX_DB_ENTRIES:
            self.cursor.execute(
                f"DELETE FROM events WHERE id IN (SELECT id FROM events ORDER BY id ASC LIMIT {count - config.MAX_DB_ENTRIES})"
            )
            self.conn.commit()
    
    def get_last_alert_time(self, person_id):
        """Get timestamp of last alert for a person ID"""
        self.cursor.execute(
            "SELECT timestamp FROM events WHERE person_id = ? ORDER BY id DESC LIMIT 1",
            (person_id,)
        )
        result = self.cursor.fetchone()
        if result:
            return datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S")
        return None
    
    def close(self):
        """Close database connection"""
        self.conn.close()


class EmailAlertManager:
    """Manage email alerts"""
    
    def __init__(self):
        self.enabled = config.ENABLE_EMAIL
        if self.enabled:
            try:
                self.yag = yagmail.SMTP(config.EMAIL_USER, config.EMAIL_PASS)
                print("[EMAIL] Email alerts initialized")
            except Exception as e:
                print(f"[EMAIL ERROR] Failed to initialize: {e}")
                self.enabled = False
    
    def send_alert(self, person_id, snapshot_path, confidence):
        """Send email alert with snapshot"""
        if not self.enabled:
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            subject = f"{config.EMAIL_SUBJECT} (ID: {person_id})"
            contents = f"""
            Security Alert
            
            Person ID: {person_id}
            Time: {timestamp}
            Confidence: {confidence:.2%}
            
            Snapshot attached.
            """
            
            self.yag.send(
                to=config.EMAIL_RECEIVER,
                subject=subject,
                contents=contents,
                attachments=snapshot_path
            )
            print(f"[EMAIL] Alert sent for Person ID {person_id}")
            return True
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send: {e}")
            return False


class DetectionTracker:
    """Track detections and manage alert cooldowns"""
    
    def __init__(self):
        self.person_timers = defaultdict(lambda: {"first_seen": None, "last_alerted": None})
        self.active_persons = set()
    
    def update(self, person_id):
        """Update tracking info for a person"""
        current_time = time.time()
        
        if self.person_timers[person_id]["first_seen"] is None:
            self.person_timers[person_id]["first_seen"] = current_time
        
        self.active_persons.add(person_id)
        return current_time - self.person_timers[person_id]["first_seen"]
    
    def should_alert(self, person_id, duration):
        """Check if we should send alert for this person"""
        current_time = time.time()
        last_alert = self.person_timers[person_id]["last_alerted"]
        
        # Check minimum duration
        if duration < config.MIN_DETECTION_DURATION:
            return False
        
        # Check cooldown
        if last_alert is None or (current_time - last_alert) > config.ALERT_COOLDOWN:
            self.person_timers[person_id]["last_alerted"] = current_time
            return True
        
        return False
    
    def cleanup_inactive(self, active_ids):
        """Remove tracking data for persons no longer in frame"""
        inactive = self.active_persons - active_ids
        for person_id in inactive:
            if person_id in self.person_timers:
                del self.person_timers[person_id]
        self.active_persons = active_ids


class VideoRecorder:
    """Manage video recording with pre-buffer"""
    
    def __init__(self):
        self.recording = False
        self.writer = None
        self.buffer = deque(maxlen=int(config.VIDEO_PRE_BUFFER * config.VIDEO_FPS))
        self.record_start_time = None
        self.current_filename = None
    
    def add_frame(self, frame):
        """Add frame to pre-buffer"""
        self.buffer.append(frame.copy())
    
    def start_recording(self, frame_shape):
        """Start recording video"""
        if self.recording:
            return self.current_filename
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_filename = f"{config.VIDEO_CLIPS_DIR}/clip_{timestamp}.mp4"
        
        fourcc = cv2.VideoWriter_fourcc(*config.VIDEO_CODEC)
        self.writer = cv2.VideoWriter(
            self.current_filename,
            fourcc,
            config.VIDEO_FPS,
            (frame_shape[1], frame_shape[0])
        )
        
        # Write pre-buffered frames
        for buffered_frame in self.buffer:
            self.writer.write(buffered_frame)
        
        self.recording = True
        self.record_start_time = time.time()
        print(f"[VIDEO] Recording started: {self.current_filename}")
        return self.current_filename
    
    def write_frame(self, frame):
        """Write frame to video file"""
        if self.recording and self.writer:
            self.writer.write(frame)
    
    def should_stop(self):
        """Check if recording duration exceeded"""
        if not self.recording:
            return False
        return (time.time() - self.record_start_time) > config.VIDEO_DURATION
    
    def stop_recording(self):
        """Stop recording and save video"""
        if self.recording and self.writer:
            self.writer.release()
            self.recording = False
            print(f"[VIDEO] Recording saved: {self.current_filename}")
            filename = self.current_filename
            self.current_filename = None
            return filename
        return None
    
    def cleanup(self):
        """Release video writer"""
        if self.writer:
            self.writer.release()


def draw_detection_info(frame, box, person_id, confidence):
    """Draw bounding box and info on frame"""
    x1, y1, x2, y2 = map(int, box)
    
    # Draw bounding box
    cv2.rectangle(frame, (x1, y1), (x2, y2), config.BOX_COLOR, 2)
    
    # Draw label background
    label = f"ID:{person_id}"
    if config.DISPLAY_CONFIDENCE:
        label += f" {confidence:.2%}"
    
    (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    cv2.rectangle(frame, (x1, y1 - label_height - 10), (x1 + label_width, y1), config.BOX_COLOR, -1)
    
    # Draw text
    cv2.putText(frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, config.TEXT_COLOR, 2)
    
    return frame


def calculate_fps(prev_time):
    """Calculate and return FPS"""
    current_time = time.time()
    fps = 1 / (current_time - prev_time)
    return fps, current_time