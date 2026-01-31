import json
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import pickle


class GestureModelTrainer:
    """Train a neural network model for gesture classification"""
    
    def __init__(self, data_dir='gesture_data', model_dir='models'):
        self.data_dir = Path(data_dir)
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        self.label_encoder = LabelEncoder()
        self.model = None
        
    def load_dataset(self):
        """Load all gesture samples from data directory"""
        X = []
        y = []
        
        # Get all gesture directories
        gesture_dirs = [d for d in self.data_dir.iterdir() if d.is_dir()]
        
        if not gesture_dirs:
            raise ValueError("No gesture data found. Please collect samples first.")
        
        for gesture_dir in gesture_dirs:
            gesture_name = gesture_dir.name
            
            # Load all JSON files in the gesture directory
            for json_file in gesture_dir.glob('*.json'):
                try:
                    with open(json_file, 'r') as f:
                        data = json.load(f)
                        landmarks = data['landmarks']
                        X.append(landmarks)
                        y.append(gesture_name)
                except Exception as e:
                    print(f"Error loading {json_file}: {e}")
        
        if not X:
            raise ValueError("No valid samples found in dataset")
        
        return np.array(X), np.array(y)
    
    def build_model(self, input_shape, num_classes):
        """Build a neural network model"""
        from tensorflow.keras import Sequential
        from tensorflow.keras.layers import Dense, Dropout
        from tensorflow.keras.optimizers import Adam
        
        model = Sequential([
            Dense(256, activation='relu', input_shape=(input_shape,)),
            Dropout(0.3),
            Dense(128, activation='relu'),
            Dropout(0.3),
            Dense(64, activation='relu'),
            Dropout(0.2),
            Dense(32, activation='relu'),
            Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train(self, epochs=100, test_size=0.2, validation_split=0.2):
        """Train the model"""
        from tensorflow.keras.callbacks import EarlyStopping
        
        print("Loading dataset...")
        X, y = self.load_dataset()
        
        print(f"Dataset shape: {X.shape}")
        print(f"Unique gestures: {len(np.unique(y))}")
        print(f"Gestures: {np.unique(y)}")
        
        # Encode labels
        self.label_encoder.fit(y)
        y_encoded = self.label_encoder.transform(y)
        
        # Convert to one-hot encoding
        num_classes = len(np.unique(y))
        y_categorical = np.eye(num_classes)[y_encoded]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_categorical, test_size=test_size, random_state=42
        )
        
        print(f"Training set size: {X_train.shape[0]}")
        print(f"Test set size: {X_test.shape[0]}")
        
        # Build and train model
        self.model = self.build_model(X.shape[1], num_classes)
        
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        print("Training model...")
        history = self.model.fit(
            X_train, y_train,
            epochs=epochs,
            batch_size=16,
            validation_split=validation_split,
            callbacks=[early_stop],
            verbose=1
        )
        
        # Evaluate
        test_loss, test_accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"\nTest Accuracy: {test_accuracy*100:.2f}%")
        
        # Save model and encoder
        self.save_model()
        
        return history
    
    def save_model(self):
        """Save trained model, encoder, and class names"""
        model_path = self.model_dir / 'gesture_model.h5'
        encoder_path = self.model_dir / 'label_encoder.pkl'
        classes_path = self.model_dir / 'class_names.pkl'
        
        self.model.save(model_path)
        
        with open(encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        
        # Save class names in order
        class_names = list(self.label_encoder.classes_)
        with open(classes_path, 'wb') as f:
            pickle.dump(class_names, f)
        
        print(f"Model saved to {model_path}")
        print(f"Label encoder saved to {encoder_path}")
        print(f"Class names: {class_names}")
    
    @staticmethod
    def load_trained_model(model_dir='models'):
        """Load trained model, encoder, and class names"""
        from tensorflow.keras.models import load_model
        
        model_path = Path(model_dir) / 'gesture_model.h5'
        encoder_path = Path(model_dir) / 'label_encoder.pkl'
        classes_path = Path(model_dir) / 'class_names.pkl'
        
        if not model_path.exists() or not encoder_path.exists():
            raise FileNotFoundError("Model files not found. Train the model first.")
        
        model = load_model(model_path)
        
        with open(encoder_path, 'rb') as f:
            encoder = pickle.load(f)
        
        # Load class names if available
        class_names = None
        if classes_path.exists():
            with open(classes_path, 'rb') as f:
                class_names = pickle.load(f)
        
        return model, encoder, class_names
