import cv2
import time
import config

class FPSCounter:
    def __init__(self):
        self.prev_time = time.time()

    def update(self):
        current_time = time.time()
        fps = 1 / (current_time - self.prev_time)
        self.prev_time = current_time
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

    label = f"ID:{person_id} {confidence:.2%}"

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
        0.7,
        (0, 255, 0),
        2
    )
    return frame


def draw_recording_indicator(frame):
    cv2.putText(
        frame,
        "REC",
        (10, 60),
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
        (10, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )
    return frame


def draw_detection_count(frame, count):
    cv2.putText(
        frame,
        f"Persons: {count}",
        (10, 120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )
    return frame