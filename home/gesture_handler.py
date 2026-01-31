import cv2
import mediapipe as mp
import numpy as np
import json
import os
from datetime import datetime
from pathlib import Path

class HandGestureCollector:
    """Collects hand gesture samples using MediaPipe"""
    
    def __init__(self, data_dir='gesture_data'):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Define gesture classes and their text mappings
        self.gestures = {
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
        
    def get_hand_landmarks(self, image):
        """Extract 21 hand landmarks from image"""
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)
        
        if results.multi_hand_landmarks and len(results.multi_hand_landmarks) > 0:
            landmarks = results.multi_hand_landmarks[0]
            landmark_list = []
            
            for lm in landmarks.landmark:
                landmark_list.extend([lm.x, lm.y, lm.z])  # 21 landmarks * 3 = 63 features
            
            return landmark_list, results
        
        return None, results
    
    def collect_gesture_samples(self, gesture_name, num_samples=30):
        """Collect samples for a specific gesture"""
        if gesture_name not in self.gestures:
            print(f"Unknown gesture: {gesture_name}")
            return False
        
        gesture_dir = self.data_dir / gesture_name
        gesture_dir.mkdir(exist_ok=True)
        
        # Count existing samples
        existing_samples = len(list(gesture_dir.glob('*.json')))
        
        cap = cv2.VideoCapture(0)
        collected = 0
        
        print(f"\nCollecting samples for gesture: {gesture_name} ({self.gestures[gesture_name]})")
        print(f"Existing samples: {existing_samples}")
        print(f"Press SPACE to capture sample, ESC to finish")
        
        while collected < num_samples:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            h, w, c = frame.shape
            
            landmarks, results = self.get_hand_landmarks(frame)
            
            # Draw hand landmarks
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
            
            # Display info
            cv2.putText(frame, f"Gesture: {gesture_name}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Collected: {collected}/{num_samples}", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "SPACE=Capture, ESC=Finish", (10, 110),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
            
            cv2.imshow(f"Collecting: {gesture_name}", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' ') and landmarks:
                # Save landmark data
                sample_data = {
                    'gesture': gesture_name,
                    'landmarks': landmarks,
                    'timestamp': datetime.now().isoformat(),
                    'sample_id': existing_samples + collected
                }
                
                sample_file = gesture_dir / f"sample_{existing_samples + collected}.json"
                with open(sample_file, 'w') as f:
                    json.dump(sample_data, f)
                
                collected += 1
                print(f"Saved sample {collected}")
            
            elif key == 27:  # ESC
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"Collection complete! Total samples collected: {collected}")
        return collected > 0


class HandLandmarkExtractor:
    """Extract hand landmarks from images/video"""
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
    
    def extract_landmarks(self, image):
        """Extract landmarks from a single image"""
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)
        
        if results.multi_hand_landmarks and len(results.multi_hand_landmarks) > 0:
            landmarks = results.multi_hand_landmarks[0]
            landmark_list = []
            
            for lm in landmarks.landmark:
                landmark_list.extend([lm.x, lm.y, lm.z])
            
            return np.array(landmark_list), results
        
        return None, results
    
    def close(self):
        """Release resources"""
        self.hands.close()
