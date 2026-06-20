# ------------------ main.py ------------------
# Main AI-powered surveillance system

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

print("Starting main.py...")

import warnings
warnings.filterwarnings("ignore")

print("Importing cv2...")
import cv2
print("✓ cv2 imported")

from datetime import datetime

print("Importing config...")
import config
print("✓ config imported")

print("Importing camera...")
from camera import CameraHandler
print("✓ camera imported")

print("Importing detector...")
from detector import PersonDetector
print("✓ detector imported")

print("Importing tracker...")
from tracker import DetectionTracker
print("✓ tracker imported")

print("Importing video recorder...")
from video_recorder import VideoRecorder
print("✓ video recorder imported")

print("Importing database...")
from database import DatabaseManager
print("✓ database imported")

print("Importing email...")
from email_alert import EmailAlertManager
print("✓ email imported")

print("All imports completed!")


# -------------------------------------------------
# UI Helper Functions
# -------------------------------------------------

class FPSCounter:
    def __init__(self):
        self.prev_time = datetime.now()

    def update(self):
        current = datetime.now()
        fps = 1 / max((current - self.prev_time).total_seconds(), 0.0001)
        self.prev_time = current
        return int(fps)


def draw_detection_box(frame, bbox, person_id, confidence):
    x1, y1, x2, y2 = map(int, bbox)

    cv2.rectangle(
        frame,
        (x1, y1),
        (x2, y2),
        config.BOX_COLOR,
        2
    )

    label = f"ID:{person_id}"

    if config.DISPLAY_CONFIDENCE:
        label += f" {confidence:.2f}"

    cv2.putText(
        frame,
        label,
        (x1, y1 - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        config.TEXT_COLOR,
        2
    )

    return frame


def draw_fps(frame, fps):
    cv2.putText(
        frame,
        f"FPS: {fps}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )
    return frame


def draw_recording_indicator(frame):
    cv2.circle(frame, (30, 60), 10, (0, 0, 255), -1)

    cv2.putText(
        frame,
        "REC",
        (50, 67),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 0, 255),
        2
    )

    return frame


def draw_pause_indicator(frame):
    cv2.putText(
        frame,
        "PAUSED",
        (250, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        3
    )

    return frame


def draw_detection_count(frame, count):
    cv2.putText(
        frame,
        f"Persons: {count}",
        (10, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2
    )

    return frame


# -------------------------------------------------
# Main Surveillance Class
# -------------------------------------------------

class SurveillanceSystem:

    def __init__(self):

        print("=" * 60)
        print("AI-Powered Video Surveillance System")
        print("=" * 60)

        print("[INIT] Opening Camera...")
        self.camera = CameraHandler()

        print("[INIT] Loading Detector...")
        self.detector = PersonDetector()

        print("[INIT] Initializing Tracker...")
        self.tracker = DetectionTracker()

        self.recorder = VideoRecorder() if config.RECORD_VIDEO else None
        self.db = DatabaseManager() if config.LOG_TO_DATABASE else None
        self.email = EmailAlertManager() if config.ENABLE_EMAIL else None

        self.fps_counter = FPSCounter()
        self.paused = False

        print(f"[INIT] Target classes: {config.TARGET_CLASSES}")
        print(f"[INIT] Recording: {config.RECORD_VIDEO}")
        print(f"[INIT] Email: {config.ENABLE_EMAIL}")

        print("=" * 60)
        print("Controls:")
        print("q = quit")
        print("p = pause")
        print("s = snapshot")
        print("=" * 60)

    def process_frame(self, frame):

        results = self.detector.detect_and_track(frame)
        detections = self.detector.get_detections(results)

        annotated = frame.copy()
        active_ids = set()

        for d in detections:

            pid = d["id"]

            if pid is None:
                continue

            active_ids.add(pid)

            duration = self.tracker.update(pid)

            annotated = draw_detection_box(
                annotated,
                d["bbox"],
                pid,
                d["confidence"]
            )

            if self.tracker.should_alert(pid, duration):
                self.handle_alert(
                    pid,
                    annotated,
                    d["confidence"],
                    duration
                )

        self.tracker.cleanup_inactive(active_ids)

        self.handle_recording(frame, active_ids)

        return annotated, len(active_ids)

    def handle_recording(self, frame, active_ids):

        if not self.recorder:
            return

        self.recorder.add_frame(frame)

        if active_ids and not self.recorder.recording:
            self.recorder.start_recording(frame.shape)

        if self.recorder.recording:
            self.recorder.write_frame(frame)

            if self.recorder.should_stop() or not active_ids:
                self.recorder.stop_recording()

    def handle_alert(self, pid, frame, confidence, duration):

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        snapshot = None

        if config.SAVE_SNAPSHOTS:
            snapshot = os.path.join(
                config.DETECTIONS_DIR,
                f"person_{pid}_{ts}.jpg"
            )

            cv2.imwrite(snapshot, frame)

        if self.db:
            clip = self.recorder.current_filename if self.recorder else None

            self.db.log_event(
                pid,
                snapshot,
                confidence,
                duration,
                clip
            )

        if self.email and snapshot:
            self.email.send_alert(pid, snapshot, confidence)

        if config.PRINT_ALERTS:
            print(
                f"[ALERT] Person {pid} | "
                f"{confidence:.2%} | {duration:.1f}s"
            )

    def draw_ui(self, frame, count):

        if config.DISPLAY_FPS:
            frame = draw_fps(
                frame,
                self.fps_counter.update()
            )

        if self.recorder and self.recorder.recording:
            frame = draw_recording_indicator(frame)

        if self.paused:
            frame = draw_pause_indicator(frame)

        frame = draw_detection_count(frame, count)

        return frame

    def run(self):

        while True:

            ret, frame = self.camera.read_frame()

            if not ret:
                print("[ERROR] Camera failed.")
                break

            if not self.paused:
                frame, count = self.process_frame(frame)
            else:
                count = 0

            frame = self.draw_ui(frame, count)

            if config.SHOW_LIVE_FEED:
                cv2.imshow(
                    "AI Surveillance System",
                    frame
                )

            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break

            elif key == ord('p'):
                self.paused = not self.paused

            elif key == ord('s'):
                self.save_snapshot(frame)

        self.cleanup()

    def save_snapshot(self, frame):

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        path = os.path.join(
            config.DETECTIONS_DIR,
            f"manual_{ts}.jpg"
        )

        cv2.imwrite(path, frame)

        print(f"[SNAPSHOT] Saved -> {path}")

    def cleanup(self):

        print("[CLEANUP] Releasing resources")

        self.camera.release()

        cv2.destroyAllWindows()

        if self.recorder:
            self.recorder.cleanup()

        if self.db:
            self.db.close()


if __name__ == "__main__":
    system = SurveillanceSystem()
    system.run()