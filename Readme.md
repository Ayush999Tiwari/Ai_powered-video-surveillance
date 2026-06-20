# 🎥 AI-Powered Video Surveillance System

Professional video surveillance with YOLOv8 person detection, tracking, and smart alerts.

## 📁 File Structure

```
surveillance/
├── config.py           # Configuration settings
├── main.py            # Main application
├── camera.py          # Camera handling
├── detector.py        # YOLO detection
├── tracker.py         # Person tracking
├── video_recorder.py  # Video recording
├── database.py        # SQLite logging
├── email_alert.py     # Email notifications
├── ui_utils.py        # UI drawing functions
├── requirements.txt   # Dependencies
└── README.md         # This file
```

## ✨ Features

- ✅ Real-time person detection with YOLOv8
- ✅ Persistent ID tracking across frames
- ✅ Smart alert cooldowns (no spam)
- ✅ Video recording with 5-second pre-buffer
- ✅ Email alerts with snapshots
- ✅ SQLite database logging
- ✅ FPS counter and live display
- ✅ Pause/resume functionality
- ✅ Manual snapshot capture

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install ultralytics opencv-python torch yagmail
```

Or use requirements.txt:
```bash
pip install -r requirements.txt
```

### 2. Configure Settings

Edit `config.py`:

```python
# Enable email alerts
ENABLE_EMAIL = True
EMAIL_USER = "your_email@gmail.com"
EMAIL_PASS = "your_app_password"
EMAIL_RECEIVER = "receiver@example.com"

# Adjust detection settings
ALERT_COOLDOWN = 300  # 5 minutes
MIN_DETECTION_DURATION = 2.0  # 2 seconds
```

### 3. Run the System

```bash
python main.py
```

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `p` | Pause/Resume detection |
| `s` | Save manual snapshot |

## 📊 Configuration Options

### Camera Settings
```python
CAMERA_INDEX = 0        # Webcam index
FRAME_WIDTH = 640       # Resolution
FRAME_HEIGHT = 480
SKIP_FRAMES = 2         # Process every Nth frame
```

### Detection Settings
```python
MODEL_NAME = "yolov8n.pt"         # Model size
CONFIDENCE_THRESHOLD = 0.5         # Detection threshold
TARGET_CLASSES = ["person"]        # What to detect
MIN_DETECTION_DURATION = 2.0       # Seconds before alert
ALERT_COOLDOWN = 300               # Seconds between alerts
```

### Video Recording
```python
RECORD_VIDEO = True
VIDEO_DURATION = 15      # Record for N seconds
VIDEO_PRE_BUFFER = 5     # Save N seconds before detection
VIDEO_FPS = 20
```

## 📧 Email Setup (Gmail)

1. Enable 2-factor authentication on your Google account
2. Generate an app password: https://myaccount.google.com/apppasswords
3. Use the app password in `config.py`

## 🗄️ Database

Events are logged to `detections/events.db` with:
- Timestamp
- Person ID
- Confidence score
- Duration
- Snapshot filename
- Video clip filename

Auto-cleanup keeps the database under 10,000 entries.

## 📂 Output Files

```
detections/
├── events.db                    # SQLite database
├── person_1_20241120_143022.jpg # Snapshots
└── person_2_20241120_143045.jpg

video_clips/
├── clip_20241120_143022.mp4    # Video recordings
└── clip_20241120_143100.mp4
```

## 🎯 How It Works

1. **Camera** captures frames
2. **Detector** runs YOLOv8 with ByteTrack
3. **Tracker** maintains person IDs and durations
4. **Alert System** checks cooldown and duration
5. **Recorder** saves video clips with pre-buffer
6. **Database** logs all events
7. **Email** sends alerts with snapshots

## 🔧 Troubleshooting

### Camera not detected
```python
# Try different camera index
CAMERA_INDEX = 1  # or 2, 3, etc.
```

### Low FPS
```python
# Process fewer frames
SKIP_FRAMES = 3  # Process every 3rd frame

# Lower resolution
FRAME_WIDTH = 320
FRAME_HEIGHT = 240

# Use faster model
MODEL_NAME = "yolov8n.pt"  # Nano is fastest
```

### Email not sending
- Check app password (not regular password)
- Verify 2FA is enabled
- Check firewall/antivirus settings

## 📈 Performance Tips

- Use GPU for better performance
- Adjust `SKIP_FRAMES` based on your hardware
- Lower resolution for faster processing
- Use `yolov8n.pt` for CPU, `yolov8s.pt` for GPU

## 🛠️ Customization

### Detect Other Objects
```python
TARGET_CLASSES = ["person", "car", "dog"]
```

### Change Alert Timing
```python
MIN_DETECTION_DURATION = 5.0  # Wait 5 seconds
ALERT_COOLDOWN = 600          # Alert every 10 minutes
```

### Adjust UI Colors
```python
BOX_COLOR = (255, 0, 0)   # Blue boxes
TEXT_COLOR = (0, 255, 0)  # Green text
```

## 📝 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Feel free to improve this project! Some ideas:
- Add web dashboard
- Multi-camera support
- Cloud storage integration
- Mobile app notifications
- Motion detection zones

---

**Made   for security and surveillance applications**