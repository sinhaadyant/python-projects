"""
Test suite for Driver Drowsiness Detection System
"""

import unittest
import sys
import os
import numpy as np
import cv2

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from drowsiness_detector import DrowsinessDetector
from alert_system import AlertSystem
from config import *


class TestDrowsinessDetector(unittest.TestCase):
    """Test cases for DrowsinessDetector class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = DrowsinessDetector()
        
    def test_ear_calculation(self):
        """Test EAR calculation with known values"""
        # Create mock eye landmarks (simplified)
        eye_landmarks = np.array([
            [0.0, 0.0],  # Left corner
            [0.1, 0.1],  # Top
            [0.2, 0.0],  # Right corner
            [0.15, 0.15], # Bottom
            [0.05, 0.05], # Additional points
            [0.25, 0.05]
        ])
        
        ear = self.detector.calculate_ear(eye_landmarks)
        
        # EAR should be a positive number
        self.assertGreater(ear, 0)
        self.assertIsInstance(ear, float)
        
    def test_ear_calculation_insufficient_landmarks(self):
        """Test EAR calculation with insufficient landmarks"""
        eye_landmarks = np.array([[0.0, 0.0], [0.1, 0.1]])  # Only 2 points
        
        ear = self.detector.calculate_ear(eye_landmarks)
        
        # Should return 0 for insufficient landmarks
        self.assertEqual(ear, 0.0)
        
    def test_extract_eye_landmarks(self):
        """Test eye landmark extraction"""
        # Create mock face landmarks
        class MockLandmark:
            def __init__(self, x, y):
                self.x = x
                self.y = y
                
        class MockFaceLandmarks:
            def __init__(self):
                self.landmark = [MockLandmark(0.1 * i, 0.1 * i) for i in range(500)]
                
        face_landmarks = MockFaceLandmarks()
        eye_indices = [0, 1, 2, 3, 4, 5]
        
        eye_landmarks = self.detector.extract_eye_landmarks(face_landmarks, eye_indices)
        
        # Should return numpy array with correct shape
        self.assertIsInstance(eye_landmarks, np.ndarray)
        self.assertEqual(eye_landmarks.shape, (6, 2))
        
    def test_drowsiness_evaluation(self):
        """Test drowsiness evaluation logic"""
        # Test with high EAR (eyes open)
        high_ear = 0.4
        drowsiness = self.detector.evaluate_drowsiness(high_ear)
        self.assertFalse(drowsiness)
        
        # Test with low EAR (eyes closed)
        low_ear = 0.1
        drowsiness = self.detector.evaluate_drowsiness(low_ear)
        # Should trigger after CONSECUTIVE_FRAMES
        self.assertFalse(drowsiness)  # First frame
        
        # Simulate consecutive low EAR frames
        for _ in range(CONSECUTIVE_FRAMES):
            drowsiness = self.detector.evaluate_drowsiness(low_ear)
            
        self.assertTrue(drowsiness)
        
    def test_reset_functionality(self):
        """Test detector reset functionality"""
        # Simulate some drowsiness detection
        for _ in range(5):
            self.detector.evaluate_drowsiness(0.1)
            
        # Reset
        self.detector.reset()
        
        # Check if state is reset
        self.assertEqual(self.detector.consecutive_frames, 0)
        self.assertFalse(self.detector.drowsiness_detected)
        self.assertEqual(self.detector.frame_count, 0)


class TestAlertSystem(unittest.TestCase):
    """Test cases for AlertSystem class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.alert_system = AlertSystem()
        
    def test_alert_system_initialization(self):
        """Test alert system initialization"""
        self.assertFalse(self.alert_system.alert_active)
        self.assertEqual(self.alert_system.last_alert_time, 0)
        
    def test_alert_cooldown(self):
        """Test alert cooldown functionality"""
        # First alert should be allowed
        self.alert_system.trigger_alert("test")
        self.assertTrue(self.alert_system.is_alert_active())
        
        # Wait for alert to complete and test cooldown
        time.sleep(0.1)  # Small delay
        
        # Second alert immediately should be blocked by cooldown
        initial_count = self.alert_system.last_alert_time
        self.alert_system.trigger_alert("test")
        
        # Should not trigger new alert due to cooldown
        self.assertEqual(self.alert_system.last_alert_time, initial_count)
        
    def test_alert_status(self):
        """Test alert status information"""
        status = self.alert_system.get_alert_status()
        
        self.assertIn('active', status)
        self.assertIn('last_alert_time', status)
        self.assertIn('cooldown_remaining', status)
        
        self.assertIsInstance(status['active'], bool)
        self.assertIsInstance(status['cooldown_remaining'], float)


class TestConfiguration(unittest.TestCase):
    """Test configuration parameters"""
    
    def test_ear_threshold_range(self):
        """Test EAR threshold is in reasonable range"""
        self.assertGreater(EAR_THRESHOLD, 0)
        self.assertLess(EAR_THRESHOLD, 1)
        
    def test_consecutive_frames_positive(self):
        """Test consecutive frames is positive"""
        self.assertGreater(CONSECUTIVE_FRAMES, 0)
        
    def test_frame_dimensions(self):
        """Test frame dimensions are positive"""
        self.assertGreater(FRAME_WIDTH, 0)
        self.assertGreater(FRAME_HEIGHT, 0)
        
    def test_fps_target(self):
        """Test FPS target is reasonable"""
        self.assertGreaterEqual(FPS_TARGET, 10)
        self.assertLessEqual(FPS_TARGET, 60)


def run_tests():
    """Run all tests"""
    print("🧪 Running Driver Drowsiness Detection System Tests")
    print("=" * 60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestDrowsinessDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestAlertSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("✅ All tests passed!")
        return True
    else:
        print(f"❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        return False


if __name__ == "__main__":
    import time
    run_tests()
