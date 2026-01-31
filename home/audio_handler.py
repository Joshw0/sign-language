"""
Audio Handler Module - Text-to-Speech for Gesture Detection Results
Provides text-to-speech functionality with caching to avoid repetitive audio
Uses a queue to handle multiple speech requests safely in multi-threaded environments
"""

import pyttsx3
from threading import Thread
from queue import Queue
import time


class AudioHandler:
    """Handle text-to-speech for detected gestures using a queue"""
    
    def __init__(self, rate=150, volume=0.9, speak_cooldown=1.0):
        """
        Initialize TTS engine with a speech queue
        
        Args:
            rate: Speaking rate (50-300, default 150)
            volume: Volume level (0.0-1.0)
            speak_cooldown: Minimum seconds between speaking the same text
        """
        print("AudioHandler: Initializing TTS engine and queue...")
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)
        self.last_spoken_text = None
        self.last_spoken_time = 0.0
        self.speak_cooldown = speak_cooldown
        self.queue = Queue()
        self.running = True
        self.thread = Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        print("AudioHandler: TTS engine initialized.")
    
    def _run_loop(self):
        """Continuously process the speech queue"""
        while self.running:
            text = self.queue.get()
            if text is None:
                break
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"AudioHandler: Error speaking text from queue: {e}")
    
    def speak(self, text):
        """Queue text to speak (non-blocking)"""
        if text is None or text.strip() == '':
            return
        
        current_time = time.time()
        
        # Skip if same text spoken recently (cooldown)
        if text == self.last_spoken_text and (current_time - self.last_spoken_time < self.speak_cooldown):
            return
        
        self.last_spoken_text = text
        self.last_spoken_time = current_time
        
        # Add text to queue
        self.queue.put(text)
    
    def save_to_file(self, text, output_path='gesture_audio.wav'):
        """Save speech to file (blocking)"""
        if text is None or text.strip() == '':
            return False
        try:
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            return True
        except Exception as e:
            print(f"AudioHandler: Error saving audio: {e}")
            return False
    
    def stop(self):
        """Stop TTS engine and background thread"""
        self.running = False
        self.queue.put(None)
        self.thread.join()
        self.engine.stop()
    
    def set_voice(self, voice_id=0):
        """Set voice: 0=male, 1=female"""
        try:
            voices = self.engine.getProperty('voices')
            if voice_id < len(voices):
                self.engine.setProperty('voice', voices[voice_id].id)
        except Exception as e:
            print(f"AudioHandler: Error setting voice: {e}")


class GestureAudioBridge:
    """Bridge between gesture prediction and audio output"""
    
    def __init__(self, speak_enabled=True):
        """Initialize bridge"""
        self.audio = AudioHandler() if speak_enabled else None
        self.speak_enabled = speak_enabled
        self.gesture_audio_cache = set()  # store already spoken gestures
    
    def speak_gesture(self, gesture_text):
        """Speak a gesture text once (non-blocking)"""
        if not self.speak_enabled or self.audio is None:
            return
        
        # Only speak once per gesture
        if gesture_text in self.gesture_audio_cache:
            return
        self.gesture_audio_cache.add(gesture_text)
        
        self.audio.speak(gesture_text)
    
    def enable_audio(self):
        """Enable audio output"""
        if not self.speak_enabled:
            self.audio = AudioHandler()
            self.speak_enabled = True
    
    def disable_audio(self):
        """Disable audio output"""
        if self.speak_enabled and self.audio:
            self.audio.stop()
            self.speak_enabled = False
    
    def is_audio_enabled(self):
        """Check if audio is enabled"""
        return self.speak_enabled
