# ------------------ detector.py ------------------
# YOLO model loading and detection

import torch
from ultralytics import YOLO
import config

class PersonDetector:
    """Handle YOLO detection and tracking"""
    
    def __init__(self):
        print(f"[DETECTOR] Loading model: {config.MODEL_NAME}")
        self.model = YOLO(config.MODEL_NAME)
        self._check_device()
    
    def _check_device(self):
        """Check and display GPU/CPU status"""
        if config.USE_GPU and torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            print(f"[DETECTOR] Using GPU: {device_name}")
            self.device = "cuda"
        else:
            print("[DETECTOR] Using CPU")
            self.device = "cpu"
    
    def detect_and_track(self, frame):
        """Run detection with tracking on frame"""
        results = self.model.track(
            frame,
            tracker=config.TRACKER_TYPE,
            persist=True,
            verbose=False,
            conf=config.CONFIDENCE_THRESHOLD,
            device=self.device
        )
        return results
    
    def detect_only(self, frame):
        """Run detection without tracking"""
        results = self.model(
            frame,
            verbose=False,
            conf=config.CONFIDENCE_THRESHOLD,
            device=self.device
        )
        return results
    
    def get_detections(self, results):
        """Extract person detections from results"""
        detections = []
        
        if results[0].boxes is None or len(results[0].boxes) == 0:
            return detections
        
        for box in results[0].boxes:
            cls = int(box.cls)
            class_name = self.model.names[cls]
            
            # Filter by target classes
            if class_name not in config.TARGET_CLASSES:
                continue
            
            person_id = int(box.id) if box.id is not None else None
            confidence = float(box.conf)
            bbox = box.xyxy[0].cpu().numpy()
            
            detections.append({
                "id": person_id,
                "class": class_name,
                "confidence": confidence,
                "bbox": bbox
            })
        
        return detections
    
    def get_class_names(self):
        """Get all available class names"""
        return self.model.names