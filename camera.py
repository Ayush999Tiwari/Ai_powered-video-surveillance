# ------------------ camera.py ------------------
# Camera initialization and management

import cv2
import config

class CameraHandler:
    """Manage camera operations"""
    
    def __init__(self, camera_index=None):
        self.camera_index = camera_index or config.CAMERA_INDEX
        self.cap = None
        self.frame_count = 0
        self._initialize_camera()
    
    def _initialize_camera(self):
        """Initialize and configure camera"""
        self.cap = cv2.VideoCapture(self.camera_index)
        
        if not self.cap.isOpened():
            raise Exception(f"Camera {self.camera_index} not detected!")
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        
        # Get actual resolution (may differ from requested)
        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"[CAMERA] Opened camera {self.camera_index}")
        print(f"[CAMERA] Resolution: {actual_width}x{actual_height}")
    
    def read_frame(self):
        """Read a frame from camera"""
        ret, frame = self.cap.read()
        if ret:
            self.frame_count += 1
        return ret, frame
    
    def should_skip_frame(self):
        """Check if current frame should be skipped"""
        return self.frame_count % config.SKIP_FRAMES != 0
    
    def get_frame_size(self):
        """Get current frame dimensions"""
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return width, height
    
    def release(self):
        """Release camera resources"""
        if self.cap:
            self.cap.release()
            print("[CAMERA] Released")
    
    def is_opened(self):
        """Check if camera is opened"""
        return self.cap and self.cap.isOpened()