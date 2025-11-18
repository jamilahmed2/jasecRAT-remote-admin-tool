#!/usr/bin/env python3
"""
JasecRAT Client - Environment Diagnostic Tool
Run this first to check if your environment is properly configured
"""

import sys
import platform

print("="*60)
print("🔍 JasecRAT Client - Environment Diagnostic")
print("="*60)
print()

# Check Python version
print(f"✅ Python version: {sys.version}")
print(f"✅ Platform: {platform.system()} {platform.release()}")
print()

# Check required modules
print("📦 Checking required packages...")
print("-"*60)

required_packages = [
    ('asyncio', 'asyncio'),
    ('websockets', 'websockets'),
    ('psutil', 'psutil'),
    ('PIL', 'Pillow'),
    ('watchdog', 'watchdog'),
    ('GPUtil', 'GPUtil'),
    ('pynput', 'pynput'),
    ('pygetwindow', 'pygetwindow'),
    ('cv2', 'opencv-python-headless'),
]

missing = []
working = []

for module_name, package_name in required_packages:
    try:
        __import__(module_name)
        print(f"✅ {module_name:20} - INSTALLED")
        working.append(module_name)
    except ImportError as e:
        print(f"❌ {module_name:20} - MISSING ({e})")
        missing.append(package_name)

print()
print("="*60)
print(f"Summary: {len(working)}/{len(required_packages)} packages working")
print("="*60)
print()

if missing:
    print("⚠️  Missing packages detected!")
    print()
    print("To install missing packages, run:")
    print()
    print(f"   pip install {' '.join(missing)}")
    print()
else:
    print("✅ All required packages are installed!")
    print()

# Check for common issues
print("🔍 Checking for common issues...")
print("-"*60)

# Test asyncio
try:
    import asyncio
    async def test():
        return "OK"
    result = asyncio.run(test())
    print(f"✅ AsyncIO working: {result}")
except Exception as e:
    print(f"❌ AsyncIO error: {e}")

# Test threading
try:
    import threading
    def test_thread():
        return True
    t = threading.Thread(target=test_thread)
    t.start()
    t.join(timeout=1.0)
    print("✅ Threading working")
except Exception as e:
    print(f"❌ Threading error: {e}")

# Test screen capture
try:
    from PIL import ImageGrab, Image
    img = ImageGrab.grab(bbox=(0, 0, 100, 100))
    print(f"✅ Screen capture working ({img.size[0]}x{img.size[1]})")
except Exception as e:
    print(f"❌ Screen capture error: {e}")

# Test webcam
try:
    import cv2
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        cap.release()
        if ret:
            print(f"✅ Webcam working ({frame.shape[1]}x{frame.shape[0]})")
        else:
            print("⚠️  Webcam detected but no frame captured")
    else:
        print("⚠️  No webcam detected")
except Exception as e:
    print(f"❌ Webcam error: {e}")

print()
print("="*60)
print("🎯 Next Steps:")
print("="*60)

if missing:
    print("1. Install missing packages")
    print("2. Run this diagnostic again")
    print("3. Then run: python main.py")
else:
    print("✅ Environment is ready!")
    print("   Run: python main.py")

print()