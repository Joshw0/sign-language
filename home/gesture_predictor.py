import cv2
import numpy as np
from collections import deque
from .gesture_handler import HandLandmarkExtractor
from .model_trainer import GestureModelTrainer
from .audio_handler import GestureAudioBridge

class GesturePredictor:
    """Real-time gesture prediction with confidence thresholds and frame consistency"""
    
    def __init__(self, model_dir='models', confidence_threshold=0.7, frame_buffer_size=5, enable_audio=True):
        """
        Initialize the predictor
        
        Args:
            model_dir: Directory containing trained model
            confidence_threshold: Minimum confidence to accept prediction
            frame_buffer_size: Number of frames to check for consistency
            enable_audio: Whether to enable text-to-speech audio
        """
        self.landmark_extractor = HandLandmarkExtractor()
        model_data = GestureModelTrainer.load_trained_model(model_dir)
        self.model = model_data[0]
        self.label_encoder = model_data[1]
        self.class_names = model_data[2] if len(model_data) > 2 else None
        
        self.confidence_threshold = confidence_threshold
        self.frame_buffer = deque(maxlen=frame_buffer_size)
        self.audio_bridge = GestureAudioBridge(speak_enabled=enable_audio)
        self.gesture_text_mapping = {
            'thumbs_up': 'GOOD',
            'thumbs_down': 'BAD',
            'fist': 'STOP',
            'open_palm': 'HELLO',
            'ok_sign': 'OKAY',
            'peace': 'PEACE',
            'victory': 'VICTORY',
            'pointing': 'POINTING',
            'love': 'LOVE',
            'call_me': 'CALL'
        }
    
    def predict_single_frame(self, image):
        """Predict gesture for a single frame"""
        landmarks, results = self.landmark_extractor.extract_landmarks(image)
        
        if landmarks is None:
            return None, 0.0, results
        
        # Reshape for model prediction
        landmarks_reshaped = landmarks.reshape(1, -1)
        
        # Get prediction
        prediction = self.model.predict(landmarks_reshaped, verbose=0)
        confidence = np.max(prediction)
        predicted_class_idx = np.argmax(prediction)
        
        # Use class names if available, otherwise use label encoder
        if self.class_names is not None:
            predicted_gesture = self.class_names[predicted_class_idx]
        else:
            predicted_gesture = self.label_encoder.inverse_transform([predicted_class_idx])[0]
        
        return predicted_gesture, confidence, results
    
    def predict_with_consistency(self, image):
        """Predict with frame consistency checking"""
        gesture, confidence, results = self.predict_single_frame(image)
        
        if gesture is None or confidence < self.confidence_threshold:
            self.frame_buffer.append(None)
            return None, 0.0, results
        
        self.frame_buffer.append(gesture)
        
        # Check consistency across frames
        buffer_list = [g for g in self.frame_buffer if g is not None]
        
        if not buffer_list:
            return None, 0.0, results
        
        # Count occurrences of each gesture
        from collections import Counter
        gesture_counts = Counter(buffer_list)
        most_common_gesture, count = gesture_counts.most_common(1)[0]
        
        # Only return gesture if it appears in at least 60% of frames
        consistency_ratio = count / len(buffer_list)
        
        if consistency_ratio >= 0.6:
            return most_common_gesture, confidence, results
        
        return None, 0.0, results
    
    def get_gesture_text(self, gesture):
        """Map gesture to text"""
        return self.gesture_text_mapping.get(gesture, gesture.upper())
    
    def process_video_stream(self, output_file=None):
        """Process video stream and display predictions"""
        cap = cv2.VideoCapture(0)
        
        if output_file:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            out = cv2.VideoWriter(output_file, fourcc, fps, (width, height))
        
        print("Processing video stream. Press 'q' to quit.")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            
            # Predict gesture
            gesture, confidence, results = self.predict_with_consistency(frame)
            
            # Draw landmarks if available
            if results.multi_hand_landmarks:
                from gesture_handler import HandGestureCollector
                collector = HandGestureCollector()
                for hand_landmarks in results.multi_hand_landmarks:
                    collector.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, collector.mp_hands.HAND_CONNECTIONS
                    )
            
            # Display prediction
            if gesture:
                text = self.get_gesture_text(gesture)
                confidence_text = f"{gesture} ({confidence*100:.1f}%)"
                
                # Speak the detected gesture
                print(f"GesturePredictor: Calling speak_gesture with text: '{text}'")
                self.audio_bridge.speak_gesture(text)
                
                cv2.putText(frame, text, (50, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                cv2.putText(frame, confidence_text, (50, 150),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(frame, "No gesture detected", (50, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow('Gesture Detection', frame)
            
            if output_file:
                out.write(frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        if output_file:
            out.release()
        cv2.destroyAllWindows()
    
    def close(self):
        """Release resources"""
        self.landmark_extractor.close()
        if self.audio_bridge and self.audio_bridge.audio:
            self.audio_bridge.audio.stop()
