"""
Driver Drowsiness Detection System - OpenCV Only Version
Main application using OpenCV for face and eye detection
"""

import cv2
import sys
import argparse
import time
from datetime import datetime
import os

from drowsiness_detector_opencv import DrowsinessDetectorOpenCV
from alert_system import AlertSystem
from config import *


class DriverDrowsinessAppOpenCV:
    def __init__(self, camera_id=0):
        """
        Initialize the main application
        
        Args:
            camera_id: Camera device ID (0 for default webcam)
        """
        self.camera_id = camera_id
        self.cap = None
        self.detector = DrowsinessDetectorOpenCV()
        self.alert_system = AlertSystem()
        self.running = False
        
        # Statistics
        self.start_time = None
        self.total_frames = 0
        self.drowsiness_events = 0
        
    def initialize_camera(self):
        """Initialize camera capture"""
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            if not self.cap.isOpened():
                raise Exception(f"Could not open camera {self.camera_id}")
                
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, FPS_TARGET)
            
            print(f"✅ Camera initialized successfully")
            print(f"📷 Resolution: {FRAME_WIDTH}x{FRAME_HEIGHT}")
            print(f"🎯 Target FPS: {FPS_TARGET}")
            return True
            
        except Exception as e:
            print(f"❌ Camera initialization failed: {e}")
            return False
            
    def run(self):
        """Main application loop"""
        print("🚗 Driver Drowsiness Detection System (OpenCV Version)")
        print("=" * 60)
        print(f"📍 Location: {DEFAULT_LOCATION}")
        print(f"⚙️  Eye Ratio Threshold: 0.1")
        print(f"⏱️  Consecutive Frames: {CONSECUTIVE_FRAMES}")
        print("=" * 60)
        print("Press 'q' to quit, 'r' to reset, 's' to toggle debug info")
        print()
        
        if not self.initialize_camera():
            return False
            
        self.running = True
        self.start_time = time.time()
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    print("❌ Failed to read from camera")
                    break
                    
                # Process frame for drowsiness detection
                processed_frame, drowsiness_detected, eye_ratio = self.detector.detect_drowsiness(frame)
                
                # Update statistics
                self.total_frames += 1
                
                # Handle drowsiness detection
                if drowsiness_detected:
                    self.drowsiness_events += 1
                    self.alert_system.trigger_alert("drowsiness")
                    
                # Add status information to frame
                self.draw_status_info(processed_frame)
                
                # Display frame
                cv2.imshow('Driver Drowsiness Detection (OpenCV)', processed_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('r'):
                    self.reset_system()
                elif key == ord('s'):
                    self.toggle_debug_info()
                    
        except KeyboardInterrupt:
            print("\n⏹️  Application interrupted by user")
        except Exception as e:
            print(f"❌ Application error: {e}")
        finally:
            self.cleanup()
            
        return True
        
    def draw_status_info(self, frame):
        """
        Draw status information on the frame
        
        Args:
            frame: Video frame to draw on
        """
        # Application title
        cv2.putText(frame, "Driver Drowsiness Detection (OpenCV)", (10, frame.shape[0] - 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Location
        cv2.putText(frame, f"Location: {DEFAULT_LOCATION}", (10, frame.shape[0] - 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Session statistics
        if self.start_time:
            session_time = time.time() - self.start_time
            cv2.putText(frame, f"Session Time: {session_time:.0f}s", (10, frame.shape[0] - 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, f"Drowsiness Events: {self.drowsiness_events}", (10, frame.shape[0] - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Alert status
        alert_status = self.alert_system.get_alert_status()
        if alert_status['active']:
            cv2.putText(frame, "ALERT ACTIVE", (frame.shape[1] - 200, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)
        
    def reset_system(self):
        """Reset the detection system"""
        print("🔄 Resetting system...")
        self.detector.reset()
        self.drowsiness_events = 0
        print("✅ System reset complete")
        
    def toggle_debug_info(self):
        """Toggle debug information display"""
        global SHOW_DEBUG_INFO
        SHOW_DEBUG_INFO = not SHOW_DEBUG_INFO
        status = "enabled" if SHOW_DEBUG_INFO else "disabled"
        print(f"🐛 Debug info {status}")
        
    def cleanup(self):
        """Clean up resources"""
        print("\n🧹 Cleaning up...")
        
        if self.cap:
            self.cap.release()
            
        cv2.destroyAllWindows()
        
        # Print final statistics
        if self.start_time:
            session_time = time.time() - self.start_time
            print(f"📊 Session Statistics:")
            print(f"   Total Time: {session_time:.1f} seconds")
            print(f"   Total Frames: {self.total_frames}")
            print(f"   Average FPS: {self.total_frames/session_time:.1f}")
            print(f"   Drowsiness Events: {self.drowsiness_events}")
            print(f"   Location: {DEFAULT_LOCATION}")
            
        print("✅ Cleanup complete")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Driver Drowsiness Detection System (OpenCV Version)')
    parser.add_argument('--camera', type=int, default=0, 
                       help='Camera device ID (default: 0)')
    
    args = parser.parse_args()
    
    # Check if required packages are available
    try:
        import cv2
        import numpy
        import pygame
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please install requirements: py -m pip install --user opencv-python numpy pygame")
        return False
        
    # Create and run application
    app = DriverDrowsinessAppOpenCV(camera_id=args.camera)
    success = app.run()
    
    if success:
        print("👋 Application completed successfully")
    else:
        print("❌ Application failed")
        
    return success


if __name__ == "__main__":
    main()
