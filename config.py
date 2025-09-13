"""
Configuration file for Driver Drowsiness Detection System
"""

# Drowsiness Detection Parameters
EAR_THRESHOLD = 0.25  # Eye Aspect Ratio threshold for closed eyes
CONSECUTIVE_FRAMES = 20  # Number of consecutive frames with closed eyes to trigger alert
ALERT_DURATION = 3  # Duration of alert sound in seconds

# Video Processing Parameters
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS_TARGET = 15

# Alert System Configuration
ALERT_SOUND_ENABLED = True
VISUAL_ALERT_ENABLED = True
VIBRATION_ENABLED = False  # For future mobile integration

# Performance Monitoring
SHOW_FPS = True
SHOW_DEBUG_INFO = True

# File Paths
ALERT_SOUND_PATH = "assets/alert.wav"
LOG_FILE_PATH = "logs/drowsiness_events.log"

# Location (as per user preference)
DEFAULT_LOCATION = "Bhopal, India"
