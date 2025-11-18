import cv2
import base64
import threading
import time

class WebcamCapture:
    def __init__(self):
        self.cap = None
        self.is_streaming = False
        self.stream_thread = None
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.callback = None
    
    def initialize_camera(self):
        """Initialize webcam with fallback"""
        try:
            # Try different camera indices
            for i in range(3):
                self.cap = cv2.VideoCapture(i)
                if self.cap.isOpened():
                    # Set resolution for better performance
                    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.cap.set(cv2.CAP_PROP_FPS, 15)
                    print(f"Webcam initialized on index {i}")
                    return True
            return False
        except Exception as e:
            print(f"Webcam initialization error: {e}")
            return False
    
    @staticmethod
    def capture():
        """Capture single webcam frame"""
        cap = None
        try:
            cap = cv2.VideoCapture(0)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            ret, frame = cap.read()
            if ret:
                # Encode as JPEG with compression
                _, buffer = cv2.imencode('.jpg', frame, [
                    cv2.IMWRITE_JPEG_QUALITY, 80
                ])
                return buffer.tobytes()
            return None
        except Exception as e:
            print(f"Webcam capture error: {e}")
            return None
        finally:
            if cap:
                cap.release()
    
    def start_streaming(self, callback=None, interval=0.1):
        """Start continuous webcam streaming"""
        if not self.initialize_camera():
            print("Failed to initialize webcam")
            return False
        
        self.is_streaming = True
        self.callback = callback
        self.stream_thread = threading.Thread(
            target=self._stream_loop,
            args=(interval,),
            daemon=True
        )
        self.stream_thread.start()
        return True
    
    def stop_streaming(self):
        """Stop webcam streaming"""
        self.is_streaming = False
        if self.stream_thread:
            self.stream_thread.join(timeout=2.0)
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def _stream_loop(self, interval):
        """Continuous streaming loop"""
        while self.is_streaming and self.cap and self.cap.isOpened():
            try:
                ret, frame = self.cap.read()
                if ret:
                    # Encode frame
                    _, buffer = cv2.imencode('.jpg', frame, [
                        cv2.IMWRITE_JPEG_QUALITY, 70
                    ])
                    if self.callback:
                        self.callback(buffer.tobytes())
                
                time.sleep(interval)
            except Exception as e:
                print(f"Webcam streaming error: {e}")
                time.sleep(1)