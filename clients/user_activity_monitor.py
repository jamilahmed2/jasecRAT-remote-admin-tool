import time
import json
import platform
from datetime import datetime
from pynput import keyboard, mouse
import psutil
import pygetwindow as gw
import threading

class UserActivityMonitor:
    def __init__(self):
        self.keystrokes = []
        self.mouse_clicks = []
        self.window_history = []
        self.activity_log = []
        self.last_activity = time.time()
        self.keyboard_listener = None
        self.mouse_listener = None
        self.window_tracker = None
        self.is_monitoring = False
        
    def start_monitoring(self):
        """Start monitoring user activity"""
        self.is_monitoring = True
        
        # Start keyboard listener
        self.keyboard_listener = keyboard.Listener(
            on_press=self.on_key_press,
            on_release=self.on_key_release
        )
        self.keyboard_listener.start()
        
        # Start mouse listener
        self.mouse_listener = mouse.Listener(
            on_click=self.on_mouse_click,
            on_move=self.on_mouse_move
        )
        self.mouse_listener.start()
        
        # Start window tracking in separate thread
        self.window_tracker = threading.Thread(target=self.track_active_window_continuous)
        self.window_tracker.daemon = True
        self.window_tracker.start()
    
    def stop_monitoring(self):
        """Stop monitoring user activity"""
        self.is_monitoring = False
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
    
    def on_key_press(self, key):
        """Capture keystrokes in real-time"""
        try:
            # Convert key to readable format
            key_str = self.get_key_string(key)
            
            keystroke_data = {
                'timestamp': datetime.now().isoformat(),
                'key': key_str,
                'action': 'press',
                'active_window': self.get_active_window(),
                'type': 'keystroke'
            }
            
            self.keystrokes.append(keystroke_data)
            self.last_activity = time.time()
            
            # Keep only last 500 keystrokes to prevent memory issues
            if len(self.keystrokes) > 500:
                self.keystrokes = self.keystrokes[-500:]
                
        except Exception as e:
            print(f"Key press logging error: {e}")
    
    def on_key_release(self, key):
        """Capture key releases"""
        try:
            key_str = self.get_key_string(key)
            
            keystroke_data = {
                'timestamp': datetime.now().isoformat(),
                'key': key_str,
                'action': 'release', 
                'active_window': self.get_active_window(),
                'type': 'keystroke'
            }
            
            self.keystrokes.append(keystroke_data)
            
        except Exception as e:
            print(f"Key release logging error: {e}")
    
    def get_key_string(self, key):
        """Convert key to readable string"""
        try:
            if hasattr(key, 'char') and key.char is not None:
                return key.char
            elif key == keyboard.Key.space:
                return ' '
            elif key == keyboard.Key.enter:
                return '[ENTER]'
            elif key == keyboard.Key.backspace:
                return '[BACKSPACE]'
            elif key == keyboard.Key.tab:
                return '[TAB]'
            elif key == keyboard.Key.esc:
                return '[ESC]'
            else:
                return str(key).replace('Key.', '')
        except:
            return str(key)
    
    def on_mouse_click(self, x, y, button, pressed):
        """Capture mouse clicks"""
        if pressed:
            mouse_data = {
                'timestamp': datetime.now().isoformat(),
                'x': x,
                'y': y,
                'button': str(button),
                'action': 'click',
                'active_window': self.get_active_window(),
                'type': 'mouse_click'
            }
            self.mouse_clicks.append(mouse_data)
            self.last_activity = time.time()
    
    def on_mouse_move(self, x, y):
        """Capture mouse movement for activity detection"""
        self.last_activity = time.time()
    
    def get_active_window(self):
        """Get currently active window with better error handling"""
        try:
            if platform.system() == "Windows":
                window = gw.getActiveWindow()
                return window.title if window and window.title else "Unknown"
            elif platform.system() == "Darwin":
                # macOS implementation
                return "macOS Window"
            else:
                # Linux implementation
                return "Linux Window"
        except Exception as e:
            return f"Unknown - {str(e)}"
    
    def track_active_window_continuous(self):
        """Continuously track window changes"""
        last_window = None
        while self.is_monitoring:
            try:
                current_window = self.get_active_window()
                if current_window and current_window != last_window:
                    window_data = {
                        'timestamp': datetime.now().isoformat(),
                        'window_title': current_window,
                        'duration': 0
                    }
                    self.window_history.append(window_data)
                    last_window = current_window
                    
                    # Keep only last 200 window entries
                    if len(self.window_history) > 200:
                        self.window_history = self.window_history[-200:]
                
                time.sleep(1)  # Check every second
            except Exception as e:
                print(f"Window tracking error: {e}")
                time.sleep(2)
    
    def get_recent_keystrokes(self, count=50):
        """Get recent keystrokes for real-time streaming"""
        return self.keystrokes[-count:] if self.keystrokes else []
    
    def get_idle_time(self):
        """Calculate idle time"""
        return time.time() - self.last_activity
    
    def get_activity_summary(self):
        """Get real-time activity summary"""
        idle_time = self.get_idle_time()
        return {
            'timestamp': datetime.now().isoformat(),
            'idle_time_seconds': idle_time,
            'is_active': idle_time < 300,  # 5 minutes threshold
            'active_window': self.get_active_window(),
            'keystrokes_count': len(self.keystrokes),
            'recent_keystrokes': self.get_recent_keystrokes(20),
            'mouse_clicks_count': len(self.mouse_clicks),
            'window_history_count': len(self.window_history),
            'recent_windows': self.window_history[-10:] if self.window_history else []
        }