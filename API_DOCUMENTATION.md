# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Video Stream (MJPEG)

**Endpoint**: `GET /api/video-stream/`

**Description**: Returns a continuous MJPEG (Motion JPEG) stream with live gesture predictions overlaid on the video.

**Parameters**: None

**Response**: 
- Content-Type: `multipart/x-mixed-replace; boundary=frame`
- Returns continuous JPEG frames

**Example**:
```html
<img src="http://localhost:8000/api/video-stream/" />
```

**JavaScript**:
```javascript
const videoElement = document.getElementById('video');
videoElement.src = '/api/video-stream/';
```

**Notes**:
- Stream runs continuously from camera
- Predictions are updated in real-time
- Hand landmarks drawn in green
- Gesture text and confidence overlaid on frame

---

### 2. Predict Gesture

**Endpoint**: `POST /api/predict/`

**Description**: Predict gesture from a single image frame.

**Content-Type**: `application/json`

**Request Body**:
```json
{
  "image": "base64_encoded_image_data"
}
```

**Response**:
```json
{
  "success": true,
  "gesture": "thumbs_up",
  "text": "GOOD",
  "confidence": 0.9523
}
```

**Response Fields**:
- `success` (boolean): Whether prediction was successful
- `gesture` (string): Predicted gesture name (or null if not detected)
- `text` (string): Text output for gesture (or null)
- `confidence` (float): Confidence score 0.0-1.0 (or 0.0 if not detected)

**Error Response** (if not trained):
```json
{
  "error": "Model files not found. Train the model first."
}
```

**Example with Python**:
```python
import base64
import requests
import cv2

# Read image
frame = cv2.imread('gesture.jpg')
ret, buffer = cv2.imencode('.jpg', frame)
image_data = base64.b64encode(buffer).decode()

# Send request
response = requests.post('http://localhost:8000/api/predict/', json={
    'image': image_data
})

result = response.json()
print(f"Gesture: {result['gesture']}")
print(f"Confidence: {result['confidence']*100:.1f}%")
```

**Example with JavaScript**:
```javascript
async function predictGesture(imageBase64) {
  const response = await fetch('/api/predict/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      image: imageBase64
    })
  });
  
  const result = await response.json();
  console.log(`${result.text}: ${(result.confidence*100).toFixed(1)}%`);
}
```

---

### 3. Model Status

**Endpoint**: `GET /api/model-status/`

**Description**: Get information about the trained model status and available gestures.

**Parameters**: None

**Response** (Model Ready):
```json
{
  "status": "ready",
  "message": "Model is ready for predictions",
  "gestures": [
    "thumbs_up",
    "thumbs_down",
    "fist",
    "open_palm",
    "ok_sign",
    "peace",
    "victory",
    "pointing",
    "love",
    "call_me"
  ],
  "num_gestures": 10
}
```

**Response** (Model Not Trained):
```json
{
  "status": "not_trained",
  "message": "Model has not been trained yet"
}
```

**Example with JavaScript**:
```javascript
async function checkModelStatus() {
  const response = await fetch('/api/model-status/');
  const data = await response.json();
  
  if (data.status === 'ready') {
    console.log(`Ready! Gestures: ${data.gestures.join(', ')}`);
  } else {
    console.log('Model not trained yet');
  }
}

// Call on page load
checkModelStatus();

// Check every 10 seconds
setInterval(checkModelStatus, 10000);
```

---

## Gesture Mapping

All gestures are mapped to text output:

| Gesture ID | Gesture Name | Text Output | Description |
|-----------|--------------|------------|-------------|
| 0 | thumbs_up | GOOD | Thumb pointing up |
| 1 | thumbs_down | BAD | Thumb pointing down |
| 2 | fist | STOP | Closed fist |
| 3 | open_palm | HELLO | Open hand, all fingers |
| 4 | ok_sign | OKAY | Index and thumb in circle |
| 5 | peace | PEACE | Index and middle finger up |
| 6 | victory | VICTORY | Victory sign (same as peace) |
| 7 | pointing | POINTING | Index finger pointing |
| 8 | love | LOVE | Pinky and index finger extended |
| 9 | call_me | CALL | Thumb and pinky extended |

---

## Error Codes & Messages

### 400 Bad Request
```json
{
  "error": "No image provided"
}
```
Cause: Missing `image` field in request body.

### 400 Invalid Image
```json
{
  "error": "Invalid image"
}
```
Cause: Could not decode base64 image or image format not supported.

### 500 Server Error
```json
{
  "error": "Model files not found. Train the model first."
}
```
Cause: Model hasn't been trained yet.

---

## Usage Patterns

### Real-time Webcam Processing

```python
import cv2
import requests
import base64
import json

def process_webcam():
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Encode frame to base64
        ret, buffer = cv2.imencode('.jpg', frame)
        image_data = base64.b64encode(buffer).decode()
        
        # Send to API
        response = requests.post('http://localhost:8000/api/predict/', json={
            'image': image_data
        })
        
        result = response.json()
        
        if result['success'] and result['gesture']:
            print(f"Detected: {result['text']} ({result['confidence']*100:.1f}%)")
        
        # Display frame
        cv2.imshow('Live Prediction', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    process_webcam()
```

### Batch Processing

```python
import os
import cv2
import requests
import base64
import pandas as pd

def batch_predict_images(image_folder):
    results = []
    
    for image_file in os.listdir(image_folder):
        if image_file.endswith(('.jpg', '.png', '.jpeg')):
            image_path = os.path.join(image_folder, image_file)
            
            # Read and encode image
            frame = cv2.imread(image_path)
            ret, buffer = cv2.imencode('.jpg', frame)
            image_data = base64.b64encode(buffer).decode()
            
            # Predict
            response = requests.post('http://localhost:8000/api/predict/', json={
                'image': image_data
            })
            
            result = response.json()
            results.append({
                'file': image_file,
                'gesture': result.get('gesture'),
                'text': result.get('text'),
                'confidence': result.get('confidence', 0)
            })
    
    # Save results
    df = pd.DataFrame(results)
    df.to_csv('predictions.csv', index=False)
    print(df)

# Usage
batch_predict_images('./test_images')
```

### Frontend Integration

```html
<!DOCTYPE html>
<html>
<head>
    <title>Gesture Predictor</title>
    <style>
        .container { max-width: 800px; margin: 0 auto; }
        .prediction { font-size: 2rem; color: blue; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Upload Image for Gesture Detection</h1>
        <input type="file" id="imageInput" accept="image/*">
        <button onclick="predictImage()">Predict</button>
        
        <div id="result"></div>
    </div>

    <script>
        async function predictImage() {
            const fileInput = document.getElementById('imageInput');
            const file = fileInput.files[0];
            
            if (!file) {
                alert('Please select an image');
                return;
            }
            
            // Read file as base64
            const reader = new FileReader();
            reader.onload = async (e) => {
                const imageData = e.target.result.split(',')[1];
                
                // Send to API
                const response = await fetch('/api/predict/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image: imageData })
                });
                
                const result = await response.json();
                
                // Display result
                if (result.success && result.gesture) {
                    document.getElementById('result').innerHTML = 
                        `<div class="prediction">
                            Gesture: <strong>${result.text}</strong><br>
                            Confidence: ${(result.confidence*100).toFixed(1)}%
                        </div>`;
                } else {
                    document.getElementById('result').innerHTML = 
                        '<div class="prediction">No gesture detected</div>';
                }
            };
            reader.readAsDataURL(file);
        }
    </script>
</body>
</html>
```

---

## Rate Limiting & Performance

- **Video Stream**: Continuous frames (depends on camera FPS)
- **Prediction API**: ~50-100ms per prediction (depends on CPU)
- **Model Status**: ~10ms response time

For high-volume requests, consider:
- Increasing Django worker threads
- Using GPU acceleration
- Implementing request caching

---

## Security Notes

⚠️ **Important**: The current API uses `@csrf_exempt` for easy development. For production:

1. Remove `@csrf_exempt` decorator
2. Implement proper CSRF tokens
3. Add authentication/authorization
4. Use HTTPS/TLS
5. Implement rate limiting
6. Validate input data

Example production setup:

```python
# views.py
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.middleware.csrf import csrf_protect

@require_http_methods(["POST"])
def predict_gesture(request):
    # CSRF token required
    try:
        data = json.loads(request.body)
        # ... validation ...
    except Exception as e:
        return JsonResponse({'error': 'Invalid request'}, status=400)
```

---

## Troubleshooting

### Model Not Found
- Train model first: `python manage.py train_model`
- Check if files exist: `models/gesture_model.h5` and `models/label_encoder.pkl`

### Predictions Not Updating
- Check browser console for errors
- Verify model is trained: `/api/model-status/`
- Ensure camera is working and properly lit

### High Latency
- Use GPU if available
- Reduce frame buffer size
- Optimize model complexity
- Check system resources

---

## Integration Examples

See [README.md](README.md) and [INSTALLATION.md](INSTALLATION.md) for more examples and guides.
