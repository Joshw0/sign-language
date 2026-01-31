#!/usr/bin/env python
"""
Setup verification script - checks all dependencies and configurations
"""
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print("[*] Checking Python version...")
    if sys.version_info >= (3, 10):
        print(f"    ✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
        return True
    else:
        print(f"    ✗ Python 3.10+ required, found {sys.version_info.major}.{sys.version_info.minor}")
        return False

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n[*] Checking required packages...")
    
    required_packages = {
        'django': 'Django',
        'mediapipe': 'MediaPipe',
        'cv2': 'OpenCV',
        'tensorflow': 'TensorFlow',
        'numpy': 'NumPy',
        'sklearn': 'Scikit-learn',
        'PIL': 'Pillow'
    }
    
    all_installed = True
    for import_name, display_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"    ✓ {display_name}")
        except ImportError:
            print(f"    ✗ {display_name} - NOT INSTALLED")
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Check project file structure"""
    print("\n[*] Checking project structure...")
    
    required_files = [
        'manage.py',
        'home/views.py',
        'home/gesture_handler.py',
        'home/model_trainer.py',
        'home/gesture_predictor.py',
        'home/api_views.py',
        'home/urls.py',
        'home/templates/index.html',
        'sign_lang_pr/settings.py',
        'sign_lang_pr/urls.py'
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"    ✓ {file_path}")
        else:
            print(f"    ✗ {file_path} - MISSING")
            all_exist = False
    
    return all_exist

def check_model_status():
    """Check if model is trained"""
    print("\n[*] Checking model status...")
    
    model_file = Path('models/gesture_model.h5')
    encoder_file = Path('models/label_encoder.pkl')
    
    if model_file.exists() and encoder_file.exists():
        print("    ✓ Model trained and ready")
        return True
    else:
        print("    ✗ Model not trained yet")
        print("      Run: python manage.py train_model")
        return False

def check_dataset():
    """Check if gesture data exists"""
    print("\n[*] Checking gesture dataset...")
    
    data_dir = Path('gesture_data')
    if not data_dir.exists():
        print("    ! No gesture data directory found")
        print("      This is expected before first collection")
        return True
    
    gesture_dirs = list(data_dir.glob('*/'))
    if gesture_dirs:
        print(f"    ✓ Found {len(gesture_dirs)} gesture directories")
        for gesture_dir in sorted(gesture_dirs)[:5]:
            sample_count = len(list(gesture_dir.glob('*.json')))
            print(f"      - {gesture_dir.name}: {sample_count} samples")
        return True
    else:
        print("    ! Gesture data directory is empty")
        return False

def main():
    """Run all checks"""
    print("\n" + "="*60)
    print("Sign Language to Text - Setup Verification")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version()),
        ("Dependencies", check_dependencies()),
        ("Project Structure", check_project_structure()),
        ("Dataset", check_dataset()),
        ("Model", check_model_status())
    ]
    
    print("\n" + "="*60)
    print("Verification Summary")
    print("="*60)
    
    for check_name, result in checks:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {check_name}")
    
    print("\n" + "="*60)
    
    all_critical_pass = all(result for check_name, result in checks[:-1])  # Model can be untrained
    
    if all_critical_pass:
        print("\n✓ Setup verification complete!")
        print("\nNext steps:")
        print("1. Collect gesture samples:")
        print("   python manage.py collect_gestures list")
        print("   python manage.py collect_gestures thumbs_up --samples 30")
        print("\n2. Train the model:")
        print("   python manage.py train_model")
        print("\n3. Run the server:")
        print("   python manage.py runserver")
        print("\n4. Open browser: http://localhost:8000/")
    else:
        print("\n✗ Setup verification failed!")
        print("\nPlease fix the issues above and run the setup again.")
        sys.exit(1)

if __name__ == '__main__':
    main()
