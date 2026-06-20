# ------------------ email_alert.py ------------------
# Email notification system

import yagmail
from datetime import datetime
import config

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
    
    def send_summary(self, total_detections, unique_persons):
        """Send daily summary email"""
        if not self.enabled:
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            subject = "Daily Surveillance Summary"
            contents = f"""
            Daily Summary Report
            
            Date: {timestamp}
            Total Detections: {total_detections}
            Unique Persons: {unique_persons}
            """
            
            self.yag.send(
                to=config.EMAIL_RECEIVER,
                subject=subject,
                contents=contents
            )
            print("[EMAIL] Summary email sent")
            return True
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send summary: {e}")
            return False