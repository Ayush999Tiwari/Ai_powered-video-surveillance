# ------------------ database.py ------------------
# Database management for logging events

import sqlite3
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
            delete_count = count - config.MAX_DB_ENTRIES
            self.cursor.execute(
                f"DELETE FROM events WHERE id IN (SELECT id FROM events ORDER BY id ASC LIMIT {delete_count})"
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
    
    def get_all_events(self, limit=100):
        """Get recent events"""
        self.cursor.execute(
            "SELECT * FROM events ORDER BY id DESC LIMIT ?",
            (limit,)
        )
        return self.cursor.fetchall()
    
    def close(self):
        """Close database connection"""
        self.conn.close()