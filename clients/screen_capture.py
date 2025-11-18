import base64
from io import BytesIO
from PIL import ImageGrab, Image
import time
import threading


class ScreenCapture:
    def __init__(self):
        self.is_streaming = False
        self.stream_thread = None
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.callback = None
    
    @staticmethod
    def capture():
        """Capture screen and return as JPEG bytes"""
        try:
            # Capture screen with all monitors
            screenshot = ImageGrab.grab(all_screens=True)
            
            # Resize to reduce bandwidth (max width 1280px)
            width, height = screenshot.size
            if width > 1280:
                ratio = 1280 / width
                new_height = int(height * ratio)
                screenshot = screenshot.resize((1280, new_height), Image.Resampling.LANCZOS)
            
            # Convert to JPEG bytes
            buffered = BytesIO()
            screenshot.save(buffered, format="JPEG", quality=70, optimize=True)
            return buffered.getvalue()
            
        except Exception as e:
            print(f"Screen capture error: {e}")
            return None
    
    def start_streaming(self, callback=None, interval=0.5):
        """Start continuous screen streaming"""
        self.is_streaming = True
        self.callback = callback
        self.stream_thread = threading.Thread(
            target=self._stream_loop, 
            args=(interval,),
            daemon=True
        )
        self.stream_thread.start()
    
    def stop_streaming(self):
        """Stop screen streaming"""
        self.is_streaming = False
        if self.stream_thread:
            self.stream_thread.join(timeout=2.0)
    
    def _stream_loop(self, interval):
        """Continuous streaming loop"""
        while self.is_streaming:
            try:
                frame = self.capture()
                if frame and self.callback:
                    self.callback(frame)
                time.sleep(interval)
            except Exception as e:
                print(f"Screen streaming error: {e}")
                time.sleep(1)