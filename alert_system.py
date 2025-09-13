"""
Alert System for Driver Drowsiness Detection
Handles audio, visual, and vibration alerts
"""

import pygame
import threading
import time
import os
from datetime import datetime
import logging

from config import *


class AlertSystem:
    def __init__(self):
        """Initialize the alert system"""
        self.alert_active = False
        self.alert_thread = None
        self.last_alert_time = 0
        self.alert_cooldown = 5  # Minimum seconds between alerts
        
        # Initialize pygame for audio
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Create default alert sound if not exists
        self.setup_alert_sound()
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    def setup_alert_sound(self):
        """Setup alert sound - create a simple beep if no sound file exists"""
        if not os.path.exists(ALERT_SOUND_PATH):
            # Create a simple beep sound using pygame
            self.create_beep_sound()
            
    def create_beep_sound(self):
        """Create a simple beep sound for alerts"""
        try:
            # Create assets directory if it doesn't exist
            os.makedirs(os.path.dirname(ALERT_SOUND_PATH), exist_ok=True)
            
            # Generate a beep sound
            sample_rate = 22050
            duration = 0.5  # 500ms beep
            frequency = 800  # 800 Hz
            
            frames = int(duration * sample_rate)
            arr = []
            
            for i in range(frames):
                time_val = float(i) / sample_rate
                wave = int(4096 * pygame.math.sin(2 * 3.14159 * frequency * time_val))
                arr.append([wave, wave])  # Stereo
            
            sound = pygame.sndarray.make_sound(pygame.array.array('h', arr))
            # Note: We can't save pygame sounds directly, so we'll generate the beep in real-time
            
        except Exception as e:
            print(f"Warning: Could not create beep sound: {e}")
            
    def trigger_alert(self, alert_type="drowsiness"):
        """
        Trigger an alert based on the alert type
        
        Args:
            alert_type: Type of alert ("drowsiness", "warning", etc.)
        """
        current_time = time.time()
        
        # Check cooldown to prevent spam
        if current_time - self.last_alert_time < self.alert_cooldown:
            return
            
        self.last_alert_time = current_time
        
        if not self.alert_active:
            self.alert_active = True
            
            # Start alert in separate thread to avoid blocking
            self.alert_thread = threading.Thread(
                target=self._run_alert_sequence, 
                args=(alert_type,)
            )
            self.alert_thread.daemon = True
            self.alert_thread.start()
            
    def _run_alert_sequence(self, alert_type):
        """
        Run the complete alert sequence
        
        Args:
            alert_type: Type of alert to display
        """
        try:
            # Log the alert
            self.log_alert_event(alert_type)
            
            # Audio alert
            if ALERT_SOUND_ENABLED:
                self._play_audio_alert()
                
            # Visual alert (handled by main application)
            if VISUAL_ALERT_ENABLED:
                self._show_visual_alert()
                
            # Vibration alert (for future mobile integration)
            if VIBRATION_ENABLED:
                self._trigger_vibration()
                
        except Exception as e:
            print(f"Error in alert sequence: {e}")
            self.logger.error(f"Alert system error: {e}")
        finally:
            self.alert_active = False
            
    def _play_audio_alert(self):
        """Play audio alert"""
        try:
            # Generate and play beep sound
            sample_rate = 22050
            duration = 0.3
            frequency = 1000
            
            # Create beep sound
            frames = int(duration * sample_rate)
            arr = []
            
            for i in range(frames):
                time_val = float(i) / sample_rate
                wave = int(2048 * pygame.math.sin(2 * 3.14159 * frequency * time_val))
                arr.append([wave, wave])
            
            # Play the sound multiple times for emphasis
            for _ in range(3):
                if not self.alert_active:  # Allow early termination
                    break
                    
                sound = pygame.sndarray.make_sound(pygame.array.array('h', arr))
                sound.play()
                time.sleep(0.3)
                
        except Exception as e:
            print(f"Audio alert error: {e}")
            # Fallback: system beep
            try:
                import winsound
                winsound.Beep(1000, 500)
            except:
                print("System beep not available")
                
    def _show_visual_alert(self):
        """Show visual alert (implemented by main application)"""
        # This will be handled by the main application's GUI
        pass
        
    def _trigger_vibration(self):
        """Trigger vibration alert (for mobile integration)"""
        # Placeholder for future mobile/steering wheel integration
        print("Vibration alert triggered (not implemented)")
        
    def log_alert_event(self, alert_type):
        """Log alert event"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"Alert triggered: {alert_type} at {timestamp} in {DEFAULT_LOCATION}"
        self.logger.warning(message)
        print(f"🚨 ALERT: {message}")
        
    def stop_alert(self):
        """Stop current alert"""
        self.alert_active = False
        if self.alert_thread and self.alert_thread.is_alive():
            # Wait for thread to finish (with timeout)
            self.alert_thread.join(timeout=1.0)
            
    def is_alert_active(self):
        """Check if alert is currently active"""
        return self.alert_active
        
    def get_alert_status(self):
        """Get current alert status information"""
        return {
            'active': self.alert_active,
            'last_alert_time': self.last_alert_time,
            'cooldown_remaining': max(0, self.alert_cooldown - (time.time() - self.last_alert_time))
        }
