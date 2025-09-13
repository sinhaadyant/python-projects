"""
Driver Drowsiness Detection System - OpenCV Only Version
Simplified version using only OpenCV for face and eye detection
"""

import cv2
import numpy as np
import time
from datetime import datetime
import logging
import os

from config import *


class DrowsinessDetectorOpenCV:
    def __init__(self):
        """Initialize the drowsiness detection system using OpenCV only"""
        # Load Haar cascades for face and eye detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
        # Drowsiness detection variables
        self.consecutive_frames = 0
        self.drowsiness_detected = False
        self.last_alert_time = 0
        self.frame_count = 0
        
        # Performance monitoring
        self.fps_start_time = time.time()
        self.fps_count = 0
        self.current_fps = 0
        
        # Setup logging
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for drowsiness events"""
        if not os.path.exists('logs'):
            os.makedirs('logs')
            
        logging.basicConfig(
            filename=LOG_FILE_PATH,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
    def calculate_eye_ratio(self, eye_region):
        """
        Calculate eye openness ratio using contour analysis
        
        Args:
            eye_region: Cropped eye region image
            
        Returns:
            float: Eye openness ratio (higher = more open)
        """
        # Convert to grayscale
        gray_eye = cv2.cvtColor(eye_region, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold to find eye contour
        _, thresh = cv2.threshold(gray_eye, 50, 255, cv2.THRESH_BINARY_INV)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) == 0:
            return 0.0
            
        # Get the largest contour (eye)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate eye area and bounding rectangle
        eye_area = cv2.contourArea(largest_contour)
        x, y, w, h = cv2.boundingRect(largest_contour)
        bounding_area = w * h
        
        if bounding_area == 0:
            return 0.0
            
        # Eye openness ratio
        ratio = eye_area / bounding_area
        return ratio
        
    def detect_drowsiness(self, frame):
        """
        Main drowsiness detection function using OpenCV
        
        Args:
            frame: Input video frame
            
        Returns:
            tuple: (frame_with_annotations, drowsiness_status, eye_ratio)
        """
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        drowsiness_status = False
        eye_ratio = 0.0
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) > 0:
            # Get the largest face
            face = max(faces, key=lambda x: x[2] * x[3])
            x, y, w, h = face
            
            # Draw face rectangle
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Extract face region
            face_region = gray[y:y+h, x:x+w]
            
            # Detect eyes in face region
            eyes = self.eye_cascade.detectMultiScale(face_region, 1.1, 3)
            
            if len(eyes) >= 2:
                # Sort eyes by x-coordinate (left to right)
                eyes = sorted(eyes, key=lambda x: x[0])
                
                total_eye_ratio = 0.0
                eye_count = 0
                
                for i, (ex, ey, ew, eh) in enumerate(eyes[:2]):  # Take first two eyes
                    # Adjust eye coordinates to full frame
                    eye_x = x + ex
                    eye_y = y + ey
                    
                    # Draw eye rectangle
                    cv2.rectangle(frame, (eye_x, eye_y), (eye_x+ew, eye_y+eh), (0, 255, 0), 2)
                    
                    # Extract eye region
                    eye_region = frame[eye_y:eye_y+eh, eye_x:eye_x+ew]
                    
                    if eye_region.size > 0:
                        # Calculate eye openness ratio
                        eye_openness = self.calculate_eye_ratio(eye_region)
                        total_eye_ratio += eye_openness
                        eye_count += 1
                        
                        # Label eye
                        cv2.putText(frame, f"Eye {i+1}: {eye_openness:.3f}", 
                                   (eye_x, eye_y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                if eye_count > 0:
                    eye_ratio = total_eye_ratio / eye_count
                    
                    # Drowsiness detection logic
                    drowsiness_status = self.evaluate_drowsiness(eye_ratio)
            else:
                # No eyes detected - assume drowsy
                self.consecutive_frames += 1
                drowsiness_status = self.consecutive_frames >= CONSECUTIVE_FRAMES
        else:
            # No face detected
            self.consecutive_frames = 0
            self.drowsiness_detected = False
            
        # Update frame count and FPS
        self.frame_count += 1
        self.update_fps()
        
        # Add debug information to frame
        if SHOW_DEBUG_INFO:
            self.draw_debug_info(frame, eye_ratio, drowsiness_status)
            
        return frame, drowsiness_status, eye_ratio
        
    def evaluate_drowsiness(self, eye_ratio):
        """
        Evaluate if driver is drowsy based on eye ratio
        
        Args:
            eye_ratio: Current eye openness ratio
            
        Returns:
            bool: True if drowsiness detected, False otherwise
        """
        # Threshold for closed eyes (adjusted for OpenCV method)
        closed_threshold = 0.1
        
        # Check if eyes are closed
        if eye_ratio < closed_threshold:
            self.consecutive_frames += 1
        else:
            self.consecutive_frames = 0
            self.drowsiness_detected = False
            
        # Trigger drowsiness alert if threshold exceeded
        if self.consecutive_frames >= CONSECUTIVE_FRAMES:
            if not self.drowsiness_detected:
                self.drowsiness_detected = True
                self.log_drowsiness_event()
            return True
            
        return False
        
    def log_drowsiness_event(self):
        """Log drowsiness detection event"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"Drowsiness detected at {timestamp} in {DEFAULT_LOCATION}"
        self.logger.warning(message)
        print(f"⚠️  ALERT: {message}")
        
    def update_fps(self):
        """Update FPS counter"""
        import time
        self.fps_count += 1
        if self.fps_count % 30 == 0:  # Update every 30 frames
            current_time = time.time()
            elapsed_time = current_time - self.fps_start_time
            self.current_fps = 30 / elapsed_time
            self.fps_start_time = current_time
            
    def draw_debug_info(self, frame, eye_ratio, drowsiness_status):
        """
        Draw debug information on frame
        
        Args:
            frame: Video frame to draw on
            eye_ratio: Current eye ratio value
            drowsiness_status: Current drowsiness status
        """
        # Eye ratio
        cv2.putText(frame, f"Eye Ratio: {eye_ratio:.3f}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # FPS
        if SHOW_FPS:
            cv2.putText(frame, f"FPS: {self.current_fps:.1f}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Consecutive frames
        cv2.putText(frame, f"Closed Frames: {self.consecutive_frames}", (10, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Drowsiness status
        if drowsiness_status:
            cv2.putText(frame, "DROWSINESS DETECTED!", (10, 120), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
            
            # Flash red background
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), -1)
            cv2.addWeighted(overlay, 0.2, frame, 0.8, 0, frame)
        else:
            cv2.putText(frame, "AWAKE", (10, 120), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
                       
    def reset(self):
        """Reset detector state"""
        self.consecutive_frames = 0
        self.drowsiness_detected = False
        self.frame_count = 0
