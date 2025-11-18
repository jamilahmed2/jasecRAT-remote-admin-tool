import os
import platform
import hashlib
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from datetime import datetime

class FileMonitor(FileSystemEventHandler):
    def __init__(self):
        self.file_events = []
        self.sensitive_keywords = ['password', 'secret', 'confidential', 'login']
    
    def on_modified(self, event):
        if not event.is_directory:
            try:
                self.log_file_event('modified', event.src_path)
            except (PermissionError, FileNotFoundError):
                pass  # Ignore permission errors
    
    def on_created(self, event):
        if not event.is_directory:
            try:
                self.log_file_event('created', event.src_path)
            except (PermissionError, FileNotFoundError):
                pass  # Ignore permission errors
    
    def on_deleted(self, event):
        if not event.is_directory:
            try:
                self.log_file_event('deleted', event.src_path)
            except (PermissionError, FileNotFoundError):
                pass  # Ignore permission errors
    
    def on_moved(self, event):
        if not event.is_directory:
            try:
                self.log_file_event('moved', event.src_path, event.dest_path)
            except (PermissionError, FileNotFoundError):
                pass  # Ignore permission errors
    
    def log_file_event(self, event_type, file_path, dest_path=None):
        try:
            file_size = 0
            if os.path.exists(file_path):
                try:
                    file_size = os.path.getsize(file_path)
                except (PermissionError, FileNotFoundError):
                    file_size = 0
            
            event_data = {
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'file_path': file_path,
                'file_size': file_size,
                'sensitive': self.is_sensitive_file(file_path)
            }
            
            if dest_path:
                event_data['dest_path'] = dest_path
            
            self.file_events.append(event_data)
            
            # Keep only last 500 events
            if len(self.file_events) > 500:
                self.file_events = self.file_events[-500:]
        except Exception as e:
            print(f"File monitoring error: {e}")
    
    def is_sensitive_file(self, file_path):
        """Check if file might contain sensitive data"""
        try:
            if not os.path.isfile(file_path):
                return False
            
            # Check file extension
            sensitive_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt']
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext in sensitive_extensions:
                return True
            
            # Check file name for sensitive keywords
            file_name = os.path.basename(file_path).lower()
            for keyword in self.sensitive_keywords:
                if keyword in file_name:
                    return True
            
            return False
        except:
            return False
    
    def start_monitoring(self, path=None):
        """Start monitoring file system events - enhanced to monitor all drives on Windows"""
        try:
            self.observer = Observer()
            
            if platform.system() == "Windows" and (path is None or path == '.'):
                # Monitor all available drives on Windows
                import string
                for drive_letter in string.ascii_uppercase:
                    drive_path = f"{drive_letter}:\\"
                    if os.path.exists(drive_path):
                        try:
                            self.observer.schedule(self, drive_path, recursive=True)
                            print(f"📁 Monitoring drive: {drive_path}")
                        except Exception as e:
                            print(f"⚠️ Could not monitor drive {drive_path}: {e}")
            else:
                # Use specified path or default to user home
                monitor_path = path if path else os.path.expanduser("~")
                self.observer.schedule(self, monitor_path, recursive=True)
                print(f"📁 Monitoring path: {monitor_path}")
            
            self.observer.start()
        except Exception as e:
            print(f"File monitoring start error: {e}")
    
    def stop_monitoring(self):
        """Stop monitoring file system events"""
        if hasattr(self, 'observer'):
            try:
                self.observer.stop()
                self.observer.join()
            except:
                pass