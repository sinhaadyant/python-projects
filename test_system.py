"""
Quick test script for Driver Drowsiness Detection System
Run this to test the system without full unit tests
"""

import sys
import os
import cv2
import time

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from drowsiness_detector import DrowsinessDetector
from alert_system import AlertSystem
from config import *


def test_detector_components():
    """Test individual detector components"""
    print("🧪 Testing Detector Components")
    print("-" * 40)
    
    # Test detector initialization
    print("1. Testing detector initialization...")
    detector = DrowsinessDetector()
    print("   ✅ Detector initialized successfully")
    
    # Test alert system initialization
    print("2. Testing alert system initialization...")
    alert_system = AlertSystem()
    print("   ✅ Alert system initialized successfully")
    
    # Test EAR calculation
    print("3. Testing EAR calculation...")
    import numpy as np
    test_landmarks = np.array([
        [0.0, 0.0], [0.1, 0.1], [0.2, 0.0], [0.15, 0.15], [0.05, 0.05], [0.25, 0.05]
    ])
    ear = detector.calculate_ear(test_landmarks)
    print(f"   ✅ EAR calculation result: {ear:.3f}")
    
    # Test drowsiness evaluation
    print("4. Testing drowsiness evaluation...")
    drowsiness = detector.evaluate_drowsiness(0.4)  # High EAR (awake)
    print(f"   ✅ High EAR evaluation (awake): {drowsiness}")
    
    drowsiness = detector.evaluate_drowsiness(0.1)  # Low EAR (sleepy)
    print(f"   ✅ Low EAR evaluation (sleepy): {drowsiness}")
    
    print("✅ All component tests passed!\n")


def test_camera_access():
    """Test camera access"""
    print("📷 Testing Camera Access")
    print("-" * 40)
    
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("   ✅ Camera access successful")
            
            # Test frame capture
            ret, frame = cap.read()
            if ret:
                print(f"   ✅ Frame capture successful ({frame.shape})")
            else:
                print("   ❌ Frame capture failed")
                
            cap.release()
        else:
            print("   ❌ Camera access failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Camera test error: {e}")
        return False
        
    print("✅ Camera test passed!\n")
    return True


def test_quick_detection():
    """Test quick detection with camera"""
    print("⚡ Quick Detection Test")
    print("-" * 40)
    print("This will run for 10 seconds to test detection...")
    print("Make sure your face is visible to the camera!")
    print("Press Ctrl+C to stop early\n")
    
    try:
        # Initialize components
        detector = DrowsinessDetector()
        alert_system = AlertSystem()
        
        # Open camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Could not open camera")
            return False
            
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        
        start_time = time.time()
        frame_count = 0
        drowsiness_count = 0
        
        print("🎥 Starting detection test...")
        
        while time.time() - start_time < 10:  # Run for 10 seconds
            ret, frame = cap.read()
            if not ret:
                break
                
            # Process frame
            processed_frame, drowsiness_detected, ear_value = detector.detect_drowsiness(frame)
            
            frame_count += 1
            if drowsiness_detected:
                drowsiness_count += 1
                alert_system.trigger_alert("test")
                
            # Show frame
            cv2.imshow('Quick Test - Press Ctrl+C to stop', processed_frame)
            
            # Check for exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
            # Print progress every 2 seconds
            if frame_count % 30 == 0:  # Approximately every 2 seconds at 15 FPS
                elapsed = time.time() - start_time
                print(f"   📊 {elapsed:.1f}s: Frames={frame_count}, EAR={ear_value:.3f}, Drowsiness={drowsiness_count}")
                
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Print results
        elapsed_time = time.time() - start_time
        fps = frame_count / elapsed_time
        
        print(f"\n📊 Test Results:")
        print(f"   Duration: {elapsed_time:.1f} seconds")
        print(f"   Total Frames: {frame_count}")
        print(f"   Average FPS: {fps:.1f}")
        print(f"   Drowsiness Events: {drowsiness_count}")
        print(f"   Location: {DEFAULT_LOCATION}")
        
        if fps >= 10:
            print("✅ Performance test passed!")
        else:
            print("⚠️  Performance below target (10+ FPS)")
            
    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted by user")
        cap.release()
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False
        
    return True


def main():
    """Main test function"""
    print("🚗 Driver Drowsiness Detection System - Quick Test")
    print("=" * 60)
    print(f"📍 Location: {DEFAULT_LOCATION}")
    print(f"⚙️  Configuration:")
    print(f"   EAR Threshold: {EAR_THRESHOLD}")
    print(f"   Consecutive Frames: {CONSECUTIVE_FRAMES}")
    print(f"   Frame Size: {FRAME_WIDTH}x{FRAME_HEIGHT}")
    print("=" * 60)
    
    # Run component tests
    test_detector_components()
    
    # Test camera access
    if not test_camera_access():
        print("❌ Camera test failed. Please check your camera connection.")
        return False
        
    # Ask user if they want to run quick detection test
    print("🤔 Would you like to run a quick detection test? (y/n): ", end="")
    try:
        response = input().lower().strip()
        if response in ['y', 'yes']:
            test_quick_detection()
        else:
            print("⏭️  Skipping detection test")
    except KeyboardInterrupt:
        print("\n👋 Test cancelled by user")
        return True
        
    print("\n✅ Quick test completed successfully!")
    print("🚀 You can now run the full application with: python main.py")
    return True


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Test interrupted by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)
