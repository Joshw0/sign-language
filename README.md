# Sign Language to Text - Gesture Detection System

## Project Overview

This is a complete Sign Language to Text system that uses **MediaPipe Hands** to extract hand landmarks and a custom-trained neural network to classify hand gestures in real-time. The system includes:

- **Custom Dataset Collection**: Collect samples for 10 different hand gestures
- **Neural Network Model**: Trained from scratch using TensorFlow/Keras
- **Real-time Prediction**: Process webcam feed and detect gestures with confidence thresholds
- **Frame Consistency**: Reduce flickering by checking gesture consistency across multiple frames
- **Django Backend**: Handle camera processing and provide REST APIs
- **Web Frontend**: Real-time video stream and live gesture detection display

## Features

✅ **MediaPipe Hand Detection**: Extract 21 hand landmarks (x, y, z coordinates)
✅ **Custom ML Model**: Train your own gesture classifier
✅ **10 Pre-configured Gestures**: thumbs_up, thumbs_down, fist, open_palm, ok_sign, peace, victory, pointing, love, call_me
✅ **Real-time Processing**: Process video frames at full speed
✅ **Confidence Thresholding**: Only accept predictions above confidence threshold (default: 70%)
✅ **Frame Consistency Checking**: Require gesture to appear in 60%+ of buffered frames
✅ **REST API**: Endpoints for predictions and model status
✅ **Responsive Web UI**: Beautiful, responsive frontend with live metrics

## System Architecture

```
┌─────────────────────────────────────────────┐
│         Django Web Server (Port 8000)        │
├─────────────────────────────────────────────┤
│  ┌────────────────────────────────────────┐  │
│  │   gesture_handler.py                   │  │
│  │   - MediaPipe hand extraction          │  │
│  │   - Dataset collection                 │  │
│  └────────────────────────────────────────┘  │
│                                               │
│  ┌────────────────────────────────────────┐  │
│  │   model_trainer.py                     │  │
│  │   - Neural network architecture        │  │
│  │   - Training pipeline                  │  │
│  │   - Model serialization                │  │
│  └────────────────────────────────────────┘  │
│                                               │
│  ┌────────────────────────────────────────┐  │
│  │   gesture_predictor.py                 │  │
│  │   - Real-time prediction               │  │
│  │   - Confidence & consistency checks    │  │
│  │   - Frame buffering                    │  │
│  └────────────────────────────────────────┘  │
│                                               │
│  ┌────────────────────────────────────────┐  │
│  │   api_views.py                         │  │
│  │   - Video stream endpoint (MJPEG)      │  │
│  │   - Prediction API                     │  │
│  │   - Model status endpoint               │  │
│  └────────────────────────────────────────┘  │
│                                               │
│  ┌────────────────────────────────────────┐  │
│  │   Frontend (HTML/CSS/JS)               │  │
│  │   - Live video display                 │  │
│  │   - Real-time predictions              │  │
│  │   - Confidence visualization           │  │
│  │   - Statistics tracking                │  │
│  └────────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
         ↕ Camera Feed (OpenCV)
```

## Installation & Setup

### 1. Clone/Setup Project

```bash
cd c:\Users\joshwa b\Documents\Farh_pro_main\sign_lang_pr
```

### 2. Create Virtual Environment (if not already done)

```bash
python -m venv venv310
.\venv310\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If you have issues with TensorFlow, you may need to install it separately:
```bash
pip install tensorflow
```

### 4. Run Initial Django Setup

```bash
python manage.py migrate
```

## Usage Guide

### Phase 1: Collect Training Data

Before training the model, you need to collect samples for each gesture. The system supports these 10 gestures:

| Gesture | Text Output | Description |
|---------|-------------|-------------|
| thumbs_up | GOOD | Thumb pointing upward |
| thumbs_down | BAD | Thumb pointing downward |
| fist | STOP | Hand closed in a fist |
| open_palm | HELLO | All fingers open, palm facing camera |
| ok_sign | OKAY | Index and thumb in circle |
| peace | PEACE | Index and middle fingers up |
| victory | VICTORY | Same as peace but different context |
| pointing | POINTING | Index finger pointing |
| love | LOVE | Pinky and index finger up |
| call_me | CALL | Thumb and pinky extended |

#### Collect Samples for Each Gesture

```bash
# List all available gestures
python manage.py collect_gestures list

# Collect 30 samples for a gesture (example: thumbs_up)
python manage.py collect_gestures thumbs_up --samples 30

# Collect for another gesture
python manage.py collect_gestures open_palm --samples 30

# Repeat for all 10 gestures...
```

**Tips for Data Collection**:
- Position your hand clearly in front of the camera
- Use varied lighting conditions
- Vary hand position, scale, and rotation slightly
- Press SPACE to capture each sample
- Press ESC to finish collection
- Collect at least 20-30 samples per gesture for good results

**Data Storage**: All collected samples are stored in `gesture_data/` directory as JSON files containing landmark coordinates.

### Phase 2: Train the Model

After collecting samples, train the neural network:

```bash
# Train with default settings (100 epochs)
python manage.py train_model

# Train with custom epochs
python manage.py train_model --epochs 150
```

**Training Details**:
- Model Architecture: Dense layers (256 → 128 → 64 → 32 → output)
- Activation: ReLU for hidden layers, Softmax for output
- Optimizer: Adam (learning rate: 0.001)
- Loss: Categorical Crossentropy
- Early Stopping: Stops if validation loss doesn't improve for 10 epochs

**Trained Model Files**:
- `models/gesture_model.h5` - Trained neural network
- `models/label_encoder.pkl` - Gesture label encoder

### Phase 3: Run the Application

```bash
python manage.py runserver
```

Then open your browser to: `http://localhost:8000/`

#### Using the Web Interface

1. **Check Model Status**: The system will verify if the model is trained
2. **Start Video Stream**: Click "Start Stream" button to begin camera feed
3. **Make Gestures**: Show hand gestures in front of the camera
4. **View Predictions**: See real-time gesture detection and confidence scores
5. **Monitor Stats**: Track recognition rate and average confidence

### API Endpoints

#### 1. Video Stream (MJPEG)
```
GET /api/video-stream/
```
Returns continuous MJPEG stream with gesture predictions overlaid.

#### 2. Predict Gesture
```
POST /api/predict/
Content-Type: application/json

{
  "image": "base64_encoded_image"
}
```

Response:
```json
{
  "success": true,
  "gesture": "thumbs_up",
  "text": "GOOD",
  "confidence": 0.95
}
```

#### 3. Model Status
```
GET /api/model-status/
```

Response:
```json
{
  "status": "ready",
  "message": "Model is ready for predictions",
  "gestures": ["thumbs_up", "thumbs_down", ...],
  "num_gestures": 10
}
```

## How It Works

### Hand Landmark Extraction (MediaPipe)

MediaPipe detects a hand in the camera feed and extracts **21 landmark points**:

```
Landmarks: [x0, y0, z0, x1, y1, z1, ..., x20, y20, z20]
           ^                            ^
           Landmark 0 (Wrist)           Landmark 20 (Pinky tip)
```

This creates a feature vector of **63 values** (21 landmarks × 3 coordinates).

### Gesture Classification (Custom Neural Network)

The neural network processes these 63 values through:

```
Input (63) → Dense(256) + ReLU + Dropout(0.3)
          → Dense(128) + ReLU + Dropout(0.3)
          → Dense(64) + ReLU + Dropout(0.2)
          → Dense(32) + ReLU
          → Output (10) + Softmax
```

**Output**: Probability distribution across 10 gesture classes

### Confidence & Consistency Checking

1. **Confidence Threshold**: Only predictions ≥ 70% are considered valid
2. **Frame Buffering**: Last 5 frames are buffered
3. **Consistency Check**: Gesture must appear in ≥ 60% of buffered frames
4. **Result**: More stable predictions, less flickering

## File Structure

```
sign_lang_pr/
├── manage.py
├── db.sqlite3
├── requirements.txt
├── README.md
├── gesture_data/                 # Training data (created during collection)
│   ├── thumbs_up/
│   ├── thumbs_down/
│   ├── fist/
│   └── ...
├── models/                       # Trained model (created during training)
│   ├── gesture_model.h5
│   └── label_encoder.pkl
│
├── sign_lang_pr/                 # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
└── home/                         # Main app
    ├── models.py
    ├── views.py
    ├── api_views.py              # REST API endpoints
    ├── urls.py
    ├── gesture_handler.py        # MediaPipe hand detection
    ├── model_trainer.py          # Model training
    ├── gesture_predictor.py      # Real-time prediction
    ├── management/
    │   └── commands/
    │       ├── collect_gestures.py    # Data collection command
    │       └── train_model.py         # Training command
    └── templates/
        └── index.html            # Web interface
```

## Troubleshooting

### Camera Not Detected
- Check if another application is using the camera
- Verify camera permissions in Windows
- Try restarting the application

### Model Not Training / Import Errors
```bash
# Verify TensorFlow installation
python -c "import tensorflow; print(tensorflow.__version__)"

# Reinstall if needed
pip uninstall tensorflow -y
pip install tensorflow
```

### CORS Errors
The application uses `@csrf_exempt` for API endpoints. If you still see CORS issues:

```python
# Edit settings.py and add:
CORS_ALLOWED_ORIGINS = ["http://localhost:8000"]
```

### Low Accuracy During Testing
- Ensure adequate lighting during both collection and prediction
- Collect more diverse samples (different angles, distances, lighting)
- Hold gestures steadily (at least 0.5 seconds)
- Check that hand landmarks are being detected (green dots on video)

## Performance Optimization

### Tips for Better Accuracy

1. **Data Collection**:
   - Collect 30+ samples per gesture
   - Vary hand position, rotation, and scale
   - Include different lighting conditions

2. **During Prediction**:
   - Ensure good lighting
   - Keep hand fully in frame
   - Make smooth, steady gestures
   - Wait for prediction to stabilize (frame buffering helps)

3. **Model Tuning**:
   - Adjust `confidence_threshold` in `gesture_predictor.py` (0.0 to 1.0)
   - Adjust `frame_buffer_size` for more/less stability (default: 5)
   - Retrain with more epochs if underfitting

## Advanced Usage

### Custom Gesture Addition

To add a new gesture:

1. Add to `GESTURES` dict in [home/gesture_handler.py](home/gesture_handler.py#L28):
   ```python
   'rock': 'ROCK',  # New gesture
   ```

2. Collect samples:
   ```bash
   python manage.py collect_gestures rock --samples 30
   ```

3. Retrain the model:
   ```bash
   python manage.py train_model
   ```

### Adjust Confidence Threshold

Edit [home/gesture_predictor.py](home/gesture_predictor.py#L8):

```python
# Higher = more strict, fewer false positives
predictor = GesturePredictor(confidence_threshold=0.8)  # 80%

# Lower = more lenient, more detections
predictor = GesturePredictor(confidence_threshold=0.5)  # 50%
```

## System Requirements

- **Python**: 3.10+
- **Camera**: Webcam (USB or built-in)
- **Processor**: Multi-core CPU or GPU (for faster training)
- **RAM**: 8GB+ recommended
- **GPU**: Optional (NVIDIA CUDA for faster training)

## Dependencies

- **Django 4.2.7**: Web framework
- **MediaPipe 0.10.0**: Hand detection
- **OpenCV 4.8.1.78**: Video processing
- **TensorFlow 2.14.0**: Neural network
- **NumPy 1.24.3**: Numerical computing
- **Scikit-learn 1.3.2**: Data utilities

## Next Steps

1. **Install all dependencies**: `pip install -r requirements.txt`
2. **Collect gesture samples**: `python manage.py collect_gestures list`
3. **Train the model**: `python manage.py train_model`
4. **Run the server**: `python manage.py runserver`
5. **Open browser**: http://localhost:8000/

Enjoy your Sign Language to Text system! 🖐️
