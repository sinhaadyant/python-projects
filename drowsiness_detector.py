"""
Driver Drowsiness Detection System
Core module for detecting drowsiness using Eye Aspect Ratio (EAR)
"""

import cv2
import mediapipe as mp
import numpy as np
from scipy.spatial import distance
import time
from datetime import datetime
import logging
import os

from config import *


class DrowsinessDetector:
    def __init__(self):
        """Initialize the drowsiness detection system"""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Eye landmarks for EAR calculation
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Drowsiness detection variables
        self.ear_history = []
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
        
    def calculate_ear(self, eye_landmarks):
        """
        Calculate Eye Aspect Ratio (EAR) for drowsiness detection
        
        Args:
            eye_landmarks: List of eye landmark coordinates
            
        Returns:
            float: Eye Aspect Ratio value
        """
        if len(eye_landmarks) < 6:
            return 0.0
            
        # Calculate distances for EAR formula
        vertical_1 = distance.euclidean(eye_landmarks[1], eye_landmarks[5])
        vertical_2 = distance.euclidean(eye_landmarks[2], eye_landmarks[4])
        horizontal = distance.euclidean(eye_landmarks[0], eye_landmarks[3])
        
        # Avoid division by zero
        if horizontal == 0:
            return 0.0
            
        ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return ear
        
    def extract_eye_landmarks(self, face_landmarks, eye_indices):
        """
        Extract eye landmark coordinates from face mesh
        
        Args:
            face_landmarks: MediaPipe face landmarks
            eye_indices: List of eye landmark indices
            
        Returns:
            List of eye landmark coordinates
        """
        eye_landmarks = []
        for index in eye_indices:
            landmark = face_landmarks.landmark[index]
            eye_landmarks.append([landmark.x, landmark.y])
        return np.array(eye_landmarks)
        
    def detect_drowsiness(self, frame):
        """
        Main drowsiness detection function
        
        Args:
            frame: Input video frame
            
        Returns:
            tuple: (frame_with_annotations, drowsiness_status, ear_value)
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process frame with MediaPipe
        results = self.face_mesh.process(rgb_frame)
        
        drowsiness_status = False
        ear_value = 0.0
        
        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            
            # Extract eye landmarks
            left_eye_landmarks = self.extract_eye_landmarks(face_landmarks, self.LEFT_EYE_INDICES)
            right_eye_landmarks = self.extract_eye_landmarks(face_landmarks, self.RIGHT_EYE_INDICES)
            
            # Calculate EAR for both eyes
            left_ear = self.calculate_ear(left_eye_landmarks)
            right_ear = self.calculate_ear(right_eye_landmarks)
            
            # Average EAR for both eyes
            ear_value = (left_ear + right_ear) / 2.0
            
            # Draw eye landmarks on frame
            self.draw_eye_landmarks(frame, left_eye_landmarks, right_eye_landmarks)
            
            # Drowsiness detection logic
            drowsiness_status = self.evaluate_drowsiness(ear_value)
            
        else:
            # No face detected
            self.consecutive_frames = 0
            self.drowsiness_detected = False
            
        # Update frame count and FPS
        self.frame_count += 1
        self.update_fps()
        
        # Add debug information to frame
        if SHOW_DEBUG_INFO:
            self.draw_debug_info(frame, ear_value, drowsiness_status)
            
        return frame, drowsiness_status, ear_value
        
    def draw_eye_landmarks(self, frame, left_eye, right_eye):
        """
        Draw eye landmarks on the frame
        
        Args:
            frame: Video frame to draw on
            left_eye: Left eye landmarks
            right_eye: Right eye landmarks
        """
        h, w = frame.shape[:2]
        
        # Draw left eye
        for point in left_eye:
            x, y = int(point[0] * w), int(point[1] * h)
            cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
            
        # Draw right eye
        for point in right_eye:
            x, y = int(point[0] * w), int(point[1] * h)
            cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
            
    def evaluate_drowsiness(self, ear_value):
        """
        Evaluate if driver is drowsy based on EAR value
        
        Args:
            ear_value: Current Eye Aspect Ratio value
            
        Returns:
            bool: True if drowsiness detected, False otherwise
        """
        # Check if eyes are closed (EAR below threshold)
        if ear_value < EAR_THRESHOLD:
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
        self.fps_count += 1
        if self.fps_count % 30 == 0:  # Update every 30 frames
            current_time = time.time()
            elapsed_time = current_time - self.fps_start_time
            self.current_fps = 30 / elapsed_time
            self.fps_start_time = current_time
            
    def draw_debug_info(self, frame, ear_value, drowsiness_status):
        """
        Draw debug information on frame
        
        Args:
            frame: Video frame to draw on
            ear_value: Current EAR value
            drowsiness_status: Current drowsiness status
        """
        # EAR value
        cv2.putText(frame, f"EAR: {ear_value:.3f}", (10, 30), 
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
        self.ear_history = []
        self.frame_count = 0
