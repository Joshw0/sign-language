# Configuration Guide for Sign Language to Text System

## Environment Configuration

### Development Configuration (Default)

File: `sign_lang_pr/settings.py`

```python
# Already configured for development:
DEBUG = True
ALLOWED_HOSTS = ['*']
```

### Production Configuration

For deploying to production, create a `.env` file:

```
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,127.0.0.1
SECRET_KEY=your-secure-random-key-here
GESTURE_CONFIDENCE_THRESHOLD=0.7
GESTURE_FRAME_BUFFER_SIZE=5
```

Then update settings.py:

```python
import os
from pathlib import Path

DEBUG = os.getenv('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key')
```

---

## Camera Configuration

### Default Camera (Built-in/First USB)

No configuration needed. System uses index 0:
```python
cap = cv2.VideoCapture(0)
```

### Alternative Cameras

If you have multiple cameras, edit `gesture_handler.py`:

```python
# Camera index mapping:
# 0 = First camera (default)
# 1 = Second camera
# 2 = Third camera, etc.

cap = cv2.VideoCapture(1)  # Use second camera
```

### Camera Calibration (Optional)

For better hand detection, adjust MediaPipe confidence:

In `gesture_handler.py`:

```python
self.hands = self.mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,      # Increase to 0.8 for stricter detection
    min_tracking_confidence=0.5        # Increase to 0.7 for more stable tracking
)
```

---

## Model Configuration

### Model Architecture Adjustment

Edit `model_trainer.py` to customize the neural network:

```python
def build_model(self, input_shape, num_classes):
    """Default: 256→128→64→32"""
    model = Sequential([
        Dense(512, activation='relu', input_shape=(input_shape,)),  # Increase size
        Dropout(0.5),                                                # Increase dropout
        Dense(256, activation='relu'),
        Dropout(0.4),
        Dense(128, activation='relu'),
        Dropout(0.3),
        Dense(64, activation='relu'),
        Dense(num_classes, activation='softmax')
    ])
```

### Learning Rate Adjustment

```python
# In model.compile():
model.compile(
    optimizer=Adam(learning_rate=0.0001),  # Decrease for slower, more stable training
    loss='categorical_crossentropy',
    metrics=['accuracy']
)
```

### Batch Size Adjustment

```python
# In model.fit():
model.fit(
    X_train, y_train,
    epochs=epochs,
    batch_size=32,  # Increase for faster training, decrease for more stable
    validation_split=validation_split,
    callbacks=[early_stop],
    verbose=1
)
```

---

## Prediction Configuration

### Confidence Threshold

Controls how strict the system is about accepting predictions.

In `gesture_predictor.py`:

```python
# Higher = stricter, fewer false positives
predictor = GesturePredictor(confidence_threshold=0.9)  # 90% - very strict

# Recommended:
predictor = GesturePredictor(confidence_threshold=0.7)  # 70% - balanced

# Lower = more lenient, more detections
predictor = GesturePredictor(confidence_threshold=0.5)  # 50% - very lenient
```

### Frame Buffer Size

Number of frames to check for consistency. Higher = more stable but slower response.

```python
# More responsive to changes, less stable
predictor = GesturePredictor(frame_buffer_size=3)

# Balanced (default)
predictor = GesturePredictor(frame_buffer_size=5)

# Very stable, slower response
predictor = GesturePredictor(frame_buffer_size=10)
```

### Consistency Requirement

Minimum percentage of frames that must match in buffer.

In `gesture_predictor.py`, find:

```python
# Current: 60% consistency required
if consistency_ratio >= 0.6:
    return most_common_gesture, confidence, results

# Change to more strict:
if consistency_ratio >= 0.8:  # 80% - very stable
    return most_common_gesture, confidence, results

# Or less strict:
if consistency_ratio >= 0.4:  # 40% - responds faster
    return most_common_gesture, confidence, results
```

---

## Data Collection Configuration

### Sample Collection Settings

Edit `gesture_handler.py`:

```python
# Adjust MediaPipe detection sensitivity
self.hands = self.mp_hands.Hands(
    static_image_mode=False,           # Use video mode
    max_num_hands=1,                   # Only detect one hand
    min_detection_confidence=0.7,      # Adjust if hand not detected
    min_tracking_confidence=0.5
)
```

### Number of Samples per Gesture

```bash
# Collect more samples for better accuracy
python manage.py collect_gestures thumbs_up --samples 50  # Instead of 30

# Quick collection for testing
python manage.py collect_gestures thumbs_up --samples 10  # Quick test
```

---

## Performance Tuning

### For Speed (Real-time Processing)

1. **Reduce model size**:
```python
# In model_trainer.py
Dense(128, activation='relu')  # Instead of 256
Dense(64, activation='relu')   # Instead of 128
```

2. **Use GPU acceleration**:
```bash
pip install tensorflow[and-cuda]==2.14.0
```

3. **Reduce frame buffer**:
```python
predictor = GesturePredictor(frame_buffer_size=3)
```

### For Accuracy (Better Results)

1. **Increase model size**:
```python
# In model_trainer.py
Dense(512, activation='relu')
Dense(256, activation='relu')
```

2. **Collect more data**:
```bash
python manage.py collect_gestures thumbs_up --samples 100
```

3. **Train longer**:
```bash
python manage.py train_model --epochs 200
```

4. **Increase consistency requirement**:
```python
# In gesture_predictor.py
if consistency_ratio >= 0.9:  # Very strict
```

---

## Logging Configuration

### Enable Detailed Logging

Add to `settings.py`:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'debug.log',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
    },
}
```

### Enable TensorFlow Logging

```python
import logging
logging.basicConfig(level=logging.INFO)
import tensorflow as tf
tf.get_logger().setLevel(logging.INFO)
```

---

## Django Server Configuration

### Run on Different Port

```bash
python manage.py runserver 8001  # Use port 8001 instead of 8000
```

### Run on All Network Interfaces

```bash
python manage.py runserver 0.0.0.0:8000  # Accessible from other machines
```

### Enable Threaded Mode

```bash
python manage.py runserver --nothreading  # Single-threaded
python manage.py runserver --noreload      # No auto-reload
```

### Production Server (Gunicorn)

```bash
pip install gunicorn
gunicorn sign_lang_pr.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

---

## Database Configuration

### SQLite (Default, Development)

```python
# In settings.py (already configured)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### PostgreSQL (Production)

```bash
pip install psycopg2-binary
```

```python
# In settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'gesture_db',
        'USER': 'postgres',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## Static Files Configuration

### For Development (Default)

```python
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
```

### For Production

```bash
python manage.py collectstatic --noinput
```

---

## API Configuration

### Enable CORS for External Requests

```bash
pip install django-cors-headers
```

Add to `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    # ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "https://yourdomain.com",
]
```

---

## Memory Management

### Limit Cache Size

```python
# In settings.py (for large datasets)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
        'OPTIONS': {
            'MAX_ENTRIES': 1000
        }
    }
}
```

### Model Memory Usage

To reduce memory during inference:

```python
# In gesture_predictor.py
import tensorflow as tf
tf.config.run_functions_eagerly(True)
tf.config.experimental.run_functions_eagerly(True)
```

---

## Security Configuration

### Generate Secure Secret Key

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Add to settings.py:

```python
SECRET_KEY = 'your-generated-key-here'
```

### Enable HTTPS

```python
# In settings.py (production)
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

---

## Troubleshooting Configurations

### Low Memory / OutOfMemory Errors

```python
# Reduce batch size
batch_size=8  # Instead of 16

# Reduce model size
Dense(128, activation='relu')  # Instead of 256

# Reduce frame buffer
frame_buffer_size=3  # Instead of 5
```

### High CPU Usage

```python
# Disable threading
python manage.py runserver --nothreading

# Reduce frame processing rate
# Increase sleep between predictions
```

### GPU Memory Issues

```python
# Limit GPU memory growth
import tensorflow as tf
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
```

---

## Quick Configuration Presets

### Speed-Optimized Configuration

```bash
# Use small model, fast inference
# Edit gesture_predictor.py:
confidence_threshold = 0.6
frame_buffer_size = 3

# Train with fewer layers
# Edit model_trainer.py - use smaller Dense layers
```

### Accuracy-Optimized Configuration

```bash
# Use large model, more stable
# Edit gesture_predictor.py:
confidence_threshold = 0.8
frame_buffer_size = 10

# Train with more data and layers
python manage.py collect_gestures <gesture> --samples 100
python manage.py train_model --epochs 300
```

### Balanced Configuration (Default)

```bash
# Good balance between speed and accuracy
# No changes needed from defaults
```

---

## Configuration Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Django migrations applied: `python manage.py migrate`
- [ ] Settings.py updated for your environment
- [ ] Camera detected and working
- [ ] MediaPipe hand detection tested
- [ ] Training data collected
- [ ] Model trained and saved
- [ ] Web server started: `python manage.py runserver`
- [ ] Frontend accessible at http://localhost:8000/

---

For more information, see:
- [README.md](README.md)
- [INSTALLATION.md](INSTALLATION.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
