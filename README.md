# Driver Drowsiness Detection System

A real-time computer vision system that detects driver drowsiness using Eye Aspect Ratio (EAR) analysis and provides immediate alerts to prevent accidents.

## 🌟 Features

- **Real-time Detection**: Monitors driver's eyes using webcam feed
- **Eye Aspect Ratio (EAR) Analysis**: Accurate drowsiness detection using facial landmarks
- **Immediate Alerts**: Audio and visual warnings when drowsiness is detected
- **Configurable Thresholds**: Adjustable sensitivity settings
- **Performance Optimized**: Runs at 15+ FPS on standard hardware
- **Location Tracking**: Logs events with location information (Bhopal, India)
- **Comprehensive Logging**: Records all drowsiness events with timestamps

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Webcam or USB camera
- Windows/Linux/MacOS

### Installation

1. **Clone or download the project files**

2. **Install dependencies** [[memory:4332594]]:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the system**:
   ```bash
   python main.py
   ```

### Quick Test

Before running the full system, test your setup:
```bash
python test_system.py
```

## 📋 System Requirements

### Hardware
- **Camera**: USB webcam or built-in camera
- **CPU**: Multi-core processor recommended
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 100MB for application files

### Software
- **Python**: 3.7+
- **OpenCV**: 4.8.1.78
- **MediaPipe**: 0.10.7
- **NumPy**: 1.24.3
- **Pygame**: 2.5.2

## 🎮 Usage

### Main Application
```bash
python main.py [options]
```

**Options:**
- `--camera 1`: Use camera device 1 (default: 0)
- `--test`: Run in test mode
- `--video path/to/video.mp4`: Test with video file

### Controls
- **Q**: Quit application
- **R**: Reset detection system
- **S**: Toggle debug information

### Configuration
Edit `config.py` to adjust settings:

```python
# Drowsiness Detection Parameters
EAR_THRESHOLD = 0.25          # Eye closure threshold
CONSECUTIVE_FRAMES = 20       # Frames before alert
ALERT_DURATION = 3            # Alert duration in seconds

# Video Processing
FRAME_WIDTH = 640             # Camera resolution
FRAME_HEIGHT = 480
FPS_TARGET = 15               # Target frame rate

# Location (customizable)
DEFAULT_LOCATION = "Bhopal, India"
```

## 🔧 How It Works

### 1. Face Detection
- Uses MediaPipe for real-time face detection
- Tracks facial landmarks including eye regions

### 2. Eye Aspect Ratio (EAR) Calculation
- Calculates EAR using eye landmark coordinates
- Formula: `EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)`
- Lower EAR indicates closed eyes

### 3. Drowsiness Detection Logic
- Monitors EAR values in real-time
- Triggers alert when eyes remain closed for specified duration
- Configurable thresholds for sensitivity adjustment

### 4. Alert System
- **Audio**: Beep sounds and system alerts
- **Visual**: Screen overlays and status indicators
- **Logging**: Event recording with timestamps

## 📊 Performance Metrics

### Target Specifications
- **Accuracy**: >90% correct drowsiness detection
- **Latency**: <1 second alert response time
- **Frame Rate**: 15+ FPS processing
- **False Alarm Rate**: <10%

### System Architecture
```
Camera → Face Detection → Eye Tracking → EAR Calculation → Drowsiness Logic → Alert System
```

## 🧪 Testing

### Unit Tests
```bash
python -m unittest tests.test_drowsiness_detector
```

### Quick System Test
```bash
python test_system.py
```

### Manual Testing
1. Run `python main.py`
2. Position face in camera view
3. Close eyes for 2-3 seconds
4. Verify alert triggers

## 📁 Project Structure

```
driver-drowsiness-detection/
├── main.py                    # Main application
├── drowsiness_detector.py     # Core detection logic
├── alert_system.py           # Alert handling
├── config.py                 # Configuration settings
├── test_system.py            # Quick test script
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── assets/                   # Alert sounds and media
├── logs/                     # Event logs
└── tests/                    # Unit tests
    └── test_drowsiness_detector.py
```

## 🎯 Use Cases

### Primary Users
- **Truck Drivers**: Long-haul transportation safety
- **Taxi/Cab Drivers**: Urban and intercity travel
- **Long-distance Commuters**: Highway safety

### Scenarios
1. **Highway Driving**: Continuous monitoring during long trips
2. **Night Driving**: Enhanced safety in low-light conditions
3. **Fleet Management**: Driver safety monitoring and reporting

## ⚙️ Configuration Options

### Detection Sensitivity
- **High Sensitivity**: Lower EAR threshold, fewer frames
- **Low Sensitivity**: Higher EAR threshold, more frames
- **Custom**: Adjust both parameters for specific needs

### Alert Preferences
- **Audio Only**: Sound alerts without visual overlay
- **Visual Only**: Screen indicators without sound
- **Combined**: Both audio and visual alerts

### Performance Tuning
- **Resolution**: Lower for better performance
- **Frame Rate**: Adjust based on hardware capabilities
- **Processing**: Enable/disable debug information

## 🚨 Troubleshooting

### Common Issues

**Camera not detected:**
- Check camera connection
- Try different camera ID: `python main.py --camera 1`
- Verify camera permissions

**Low performance:**
- Reduce frame resolution in `config.py`
- Close other applications
- Use dedicated graphics processing

**False alarms:**
- Increase `EAR_THRESHOLD` in `config.py`
- Increase `CONSECUTIVE_FRAMES` for more stability
- Ensure good lighting conditions

**Audio alerts not working:**
- Check system volume
- Verify pygame installation
- Test with system beep fallback

### Performance Optimization

**For Raspberry Pi:**
- Reduce frame size to 320x240
- Lower FPS target to 10
- Use optimized OpenCV build

**For High-End Systems:**
- Increase frame size for better accuracy
- Enable all debug features
- Use higher FPS targets

## 📈 Future Enhancements

### Planned Features
- **Mobile Integration**: Smartphone app with vibration alerts
- **Cloud Analytics**: Fleet management dashboard
- **Steering Integration**: Vehicle system integration
- **Health Monitoring**: Heart rate and fatigue sensors

### Advanced Capabilities
- **Machine Learning**: Improved detection accuracy
- **Multi-driver**: Support for multiple drivers
- **Weather Adaptation**: Adjust for lighting conditions
- **Predictive Analysis**: Fatigue prediction models

## 📄 License

This project is developed for educational and safety purposes. Please ensure compliance with local regulations when deploying in vehicles.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## 📞 Support

For technical support or questions:
- Check the troubleshooting section
- Run the test suite: `python test_system.py`
- Review configuration options in `config.py`

---

**⚠️ Safety Notice**: This system is designed to assist drivers but should not replace proper rest and safe driving practices. Always ensure adequate rest before driving long distances.

**📍 Location**: Default location set to Bhopal, India as per user preference.
# python-projects
