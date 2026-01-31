# Installation & Configuration Guide

## Step-by-Step Installation

### Prerequisites
- Windows 10/11
- Python 3.10 installed
- Webcam (USB or built-in)
- Git (optional, for version control)

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd c:\Users\joshwa b\Documents\Farh_pro_main\sign_lang_pr

# Activate virtual environment
.\venv310\Scripts\activate

# Install all required packages
pip install -r requirements.txt
```

**Note**: TensorFlow installation may take several minutes on first install. This is normal.

### Step 2: Verify Installation

```bash
# Run setup verification script
python verify_setup.py
```

Expected output:
```
✓ PASS: Python Version
✓ PASS: Dependencies
✓ PASS: Project Structure
! Dataset (Expected before first collection)
✗ FAIL: Model (Expected - not trained yet)
```

### Step 3: Configure Django

```bash
# Create database and apply migrations
python manage.py migrate

# Create superuser (optional, for admin panel)
python manage.py createsuperuser
```

## Detailed Usage Instructions

### Collecting Training Data

The system requires training data for each gesture before it can make predictions.

#### 1. List Available Gestures

```bash
python manage.py collect_gestures list
```

Output:
```
Available gestures:
  - thumbs_up: GOOD
  - thumbs_down: BAD
  - fist: STOP
  - open_palm: HELLO
  - ok_sign: OKAY
  - peace: PEACE
  - victory: VICTORY
  - pointing: POINTING
  - love: LOVE
  - call_me: CALL
```

#### 2. Collect Samples for Each Gesture

For each gesture, collect samples using your webcam:

```bash
python manage.py collect_gestures thumbs_up --samples 30
```

**Step-by-step**:
1. When the window opens, position your hand clearly in front of the camera
2. Press SPACE bar to capture each sample
3. The system will save 30 samples total
4. Press ESC when done
5. Repeat for all 10 gestures

**Best Practices**:
- Ensure good lighting (natural or bright artificial light)
- Keep hand fully visible in the frame
- Vary hand position slightly (top, middle, bottom of frame)
- Vary distance from camera (closer and farther)
- Vary hand orientation (rotate wrist)
- Take breaks between gesture collections to relax

#### Example Collection Session:

```bash
# Collect 30 samples each
python manage.py collect_gestures thumbs_up --samples 30
python manage.py collect_gestures thumbs_down --samples 30
python manage.py collect_gestures fist --samples 30
python manage.py collect_gestures open_palm --samples 30
python manage.py collect_gestures ok_sign --samples 30
python manage.py collect_gestures peace --samples 30
python manage.py collect_gestures victory --samples 30
python manage.py collect_gestures pointing --samples 30
python manage.py collect_gestures love --samples 30
python manage.py collect_gestures call_me --samples 30
```

### Training the Model

After collecting samples for all gestures:

```bash
python manage.py train_model
```

**Training Process**:
1. Loads all collected samples from gesture_data/ directory
2. Preprocesses and normalizes landmark data
3. Splits into training (80%) and test (20%) sets
4. Trains neural network for up to 100 epochs
5. Uses early stopping if validation loss plateaus
6. Evaluates on test set
7. Saves model to models/gesture_model.h5
8. Saves label encoder to models/label_encoder.pkl

**Expected output**:
```
Loading dataset...
Dataset shape: (300, 63)
Unique gestures: 10
Gestures: ['thumbs_up' 'thumbs_down' 'fist' ...]
Training set size: 240
Test set size: 60
Training model...
Epoch 1/100
20/20 [==============================] - 1s 50ms/step - loss: 2.3 - accuracy: 0.125 - val_loss: 2.2 - val_accuracy: 0.200
...
Test Accuracy: 95.00%
Model saved to models/gesture_model.h5
Label encoder saved to models/label_encoder.pkl
```

### Running the Application

```bash
# Start Django development server
python manage.py runserver
```

Output:
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
January 31, 2026 - 10:00:00
Django version 4.2.7, using settings 'sign_lang_pr.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

Then open your browser to: **http://localhost:8000/**

### Using the Web Interface

1. **Model Status**: Check at top of page if model is ready
2. **Start Stream**: Click "Start Stream" button
3. **Make Gestures**: Show hand gestures to camera
4. **View Predictions**: See real-time gesture and confidence
5. **Monitor Stats**: Track recognition rate and average confidence

## Troubleshooting

### Issue: "No module named 'tensorflow'"

**Solution**:
```bash
# Uninstall and reinstall TensorFlow
pip uninstall tensorflow -y
pip install tensorflow==2.14.0
```

If still failing, try CPU-only version:
```bash
pip install tensorflow-cpu==2.14.0
```

### Issue: "Could not open camera"

**Solutions**:
1. **Check permissions**: Right-click Python → Run as administrator
2. **Close other apps**: Some apps (Zoom, Teams) may lock camera
3. **Try different camera index**: Edit gesture_handler.py, change `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)`

### Issue: Low recognition accuracy

**Causes and Solutions**:
- Poor lighting: Collect data with better lighting
- Not enough samples: Collect 50+ samples per gesture instead of 30
- Inconsistent gestures: Perform gestures more consistently during collection
- Distance variation: Collect samples at various distances from camera

**Debug Steps**:
1. Increase training epochs: `python manage.py train_model --epochs 200`
2. Collect more samples per gesture
3. Verify hand landmarks are detected (green dots on video)
4. Adjust confidence threshold in gesture_predictor.py

### Issue: "Model not trained" error

**Solution**:
```bash
# Run training
python manage.py train_model

# Verify files were created
dir models/
```

Should show:
```
gesture_model.h5
label_encoder.pkl
```

### Issue: Webcam video shows but no predictions

**Possible causes**:
1. Model not trained
2. Hand not detected (poor lighting, gesture too unclear)
3. Confidence below threshold

**Debug**:
- Check browser console for errors (F12)
- Verify hand landmarks appear as green points
- Try holding gesture steadier
- Increase brightness

### Issue: Django port already in use

**Solution**:
```bash
# Use different port
python manage.py runserver 8001

# Then visit http://localhost:8001/
```

Or find and kill process using port 8000:
```bash
# PowerShell as administrator
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: "Permission denied" when running scripts

**Solution**:
```bash
# Run PowerShell as Administrator
# Then change execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Try again
python manage.py collect_gestures thumbs_up --samples 30
```

### Issue: Predictions fluctuate too much

**Solution**: Increase frame buffer size in gesture_predictor.py:

```python
# Current: 5 frames
predictor = GesturePredictor(frame_buffer_size=10)  # Use 10 frames instead

# Or increase consistency requirement
# Change consistency_ratio >= 0.6 to >= 0.8
```

## Performance Tuning

### For Better Accuracy

**Collection Phase**:
```python
# Increase samples (more data = better model)
python manage.py collect_gestures thumbs_up --samples 50
```

**Training Phase**:
```python
# Train for more epochs
python manage.py train_model --epochs 200
```

**Prediction Phase**:
Edit gesture_predictor.py:
```python
# Increase confidence requirement (fewer false positives)
self.confidence_threshold = 0.8  # 80% instead of 70%

# Increase frame consistency (more stable predictions)
consistency_ratio = count / len(buffer_list)  # Change 0.6 to 0.8
```

### For Better Speed

**Use GPU** (if available):
```bash
# Install GPU-accelerated TensorFlow
pip install tensorflow[and-cuda]==2.14.0
```

**Reduce model complexity** (sacrifice accuracy for speed):
Edit model_trainer.py, reduce layer sizes:
```python
Dense(128, activation='relu')  # Instead of 256
Dense(64, activation='relu')   # Instead of 128
```

## Environment Variables

Create `.env` file for custom configuration (optional):

```
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CONFIDENCE_THRESHOLD=0.7
FRAME_BUFFER_SIZE=5
```

## Backup and Recovery

### Backup Model and Data

```bash
# Create backup folder
mkdir backups
mkdir backups\%date:~-4,4%%date:~-10,2%%date:~-7,2%

# Copy important files
xcopy models backups\%date:~-4,4%%date:~-10,2%%date:~-7,2%\models /E /I
xcopy gesture_data backups\%date:~-4,4%%date:~-10,2%%date:~-7,2%\gesture_data /E /I
```

### Restore from Backup

```bash
# Copy back to original location
xcopy backups\<date>\models models /E /I /Y
xcopy backups\<date>\gesture_data gesture_data /E /I /Y
```

## Next Steps

1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Verify setup: `python verify_setup.py`
3. ✅ Collect data: `python manage.py collect_gestures <gesture_name>`
4. ✅ Train model: `python manage.py train_model`
5. ✅ Run server: `python manage.py runserver`
6. ✅ Open browser: `http://localhost:8000/`

## Support & Resources

- Django Documentation: https://docs.djangoproject.com/
- MediaPipe: https://developers.google.com/mediapipe
- TensorFlow: https://www.tensorflow.org/
- OpenCV: https://opencv.org/

## Quick Commands Reference

```bash
# Virtual environment
.\venv310\Scripts\activate
deactivate

# Django management
python manage.py migrate
python manage.py collectstatic

# Data collection
python manage.py collect_gestures list
python manage.py collect_gestures thumbs_up --samples 30

# Training & verification
python manage.py train_model
python verify_setup.py

# Server
python manage.py runserver
python manage.py runserver 0.0.0.0:8000  # Allow external connections

# Debugging
python manage.py shell
python -c "import tensorflow; print(tensorflow.__version__)"
```

Happy gesture detecting! 🖐️
