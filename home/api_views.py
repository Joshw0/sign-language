import cv2
import base64
import json
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from home.gesture_predictor import GesturePredictor
from home.audio_handler import GestureAudioBridge
from pathlib import Path
import io

# Global predictor instance (persisted across requests)
_predictor = None

def get_predictor():
    """Get or create the gesture predictor instance"""
    global _predictor
    if _predictor is None:
        _predictor = GesturePredictor(enable_audio=True) # Enable audio by default
    return _predictor

def video_generator():
    """Generate frames with gesture predictions"""
    predictor = get_predictor()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Cannot open camera")
        return
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            
            # Predict gesture
            gesture, confidence, results = predictor.predict_with_consistency(frame)
            
            # Draw landmarks if available
            if results.multi_hand_landmarks:
                from home.gesture_handler import HandGestureCollector
                collector = HandGestureCollector()
                for hand_landmarks in results.multi_hand_landmarks:
                    collector.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, collector.mp_hands.HAND_CONNECTIONS
                    )
            
            # Display prediction on frame
            if gesture:
                text = predictor.get_gesture_text(gesture)
                confidence_text = f"{gesture} ({confidence*100:.1f}%)"
                
                # Speak the detected gesture
                predictor.audio_bridge.speak_gesture(text)
                
                cv2.putText(frame, text, (50, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                cv2.putText(frame, confidence_text, (50, 150),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(frame, "No gesture detected", (50, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Encode frame to JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            # MJPEG format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n'
                   b'Content-Length: ' + str(len(frame_bytes)).encode() + b'\r\n\r\n' +
                   frame_bytes + b'\r\n')
    
    finally:
        cap.release()

@csrf_exempt
@require_http_methods(["GET"])
def video_stream(request):
    """Stream video frames with gesture predictions (MJPEG format)"""
    return StreamingHttpResponse(
        video_generator(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )

@csrf_exempt
@require_http_methods(["POST"])
def predict_gesture(request):
    """
    Predict gesture from a base64 encoded image
    
    Expected JSON: {"image": "base64_encoded_image"}
    """
    try:
        data = json.loads(request.body)
        image_data = data.get('image')
        
        if not image_data:
            return JsonResponse({'error': 'No image provided'}, status=400)
        
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return JsonResponse({'error': 'Invalid image'}, status=400)
        
        # Get predictor and make prediction
        predictor = get_predictor()
        gesture, confidence, results = predictor.predict_with_consistency(frame)
        
        if gesture:
            text = predictor.get_gesture_text(gesture)
            return JsonResponse({
                'success': True,
                'gesture': gesture,
                'text': text,
                'confidence': float(confidence)
            })
        else:
            return JsonResponse({
                'success': True,
                'gesture': None,
                'text': None,
                'confidence': 0.0
            })
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@require_http_methods(["GET"])
def model_status(request):
    """Get information about the trained model"""
    try:
        model_dir = Path('models')
        model_file = model_dir / 'gesture_model.h5'
        encoder_file = model_dir / 'label_encoder.pkl'
        
        if not model_file.exists() or not encoder_file.exists():
            return JsonResponse({
                'status': 'not_trained',
                'message': 'Model has not been trained yet'
            })
        
        predictor = get_predictor()
        gestures = list(predictor.gesture_text_mapping.keys())
        
        return JsonResponse({
            'status': 'ready',
            'message': 'Model is ready for predictions',
            'gestures': gestures,
            'num_gestures': len(gestures),
            'audio_enabled': predictor.audio_bridge.is_audio_enabled()
        })
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def toggle_audio(request):
    """Enable or disable audio output"""
    try:
        predictor = get_predictor()
        data = json.loads(request.body)
        enable = data.get('enable', True)
        
        if enable:
            predictor.audio_bridge.enable_audio()
            return JsonResponse({
                'status': 'success',
                'message': 'Audio enabled',
                'audio_enabled': True
            })
        else:
            predictor.audio_bridge.disable_audio()
            return JsonResponse({
                'status': 'success',
                'message': 'Audio disabled',
                'audio_enabled': False
            })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# Import numpy for image processing
import numpy as np
