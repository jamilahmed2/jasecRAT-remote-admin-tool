import json
import PyInstaller.__main__
import os
import sys
import tempfile

def build_client(org_id, server_url, client_name):
    """Build client executable for system administration"""
    
    print(f"🔨 Building client for {client_name}...")
    
    # Create temporary config directory
    temp_dir = tempfile.mkdtemp()
    config_path = os.path.join(temp_dir, "config.json")
    
    # Store config in clear text for transparency
    config = {
        "server_url": server_url,
        "org_id": org_id,
        "client_id": client_name
    }
    
    # Use plain JSON for transparency
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
    
    print("✅ Configuration created")
    
    # PyInstaller command for legitimate admin tool
    pyinstaller_args = [
        'main.py',  # Your main client file
        
        # Basic options
        '--onefile',
        '--console',  # Show console for transparency
        '--name', f'SystemAdmin_{client_name}',  # Clear, honest naming
        
        # Data files
        '--add-data', f'{config_path};.',
        
        # Required imports
        '--hidden-import', 'websockets',
        '--hidden-import', 'psutil',
        '--hidden-import', 'PIL',
        '--hidden-import', 'PIL.Image',
        '--hidden-import', 'PIL.ImageGrab',
        '--hidden-import', 'pynput',
        '--hidden-import', 'pynput.keyboard',
        '--hidden-import', 'pynput.mouse',
        '--hidden-import', 'pygetwindow',
        '--hidden-import', 'watchdog',
        '--hidden-import', 'watchdog.observers',
        '--hidden-import', 'watchdog.events',
        '--hidden-import', 'cv2',
        '--hidden-import', 'GPUtil',
        '--hidden-import', 'wmi',
        
        # Optional compression (transparently documented)
        '--upx-dir', 'UPX' if os.path.exists('UPX') else '',
        
        # Standard build options
        '--clean',
        '--noconfirm',
        
        # Exclude unnecessary modules to reduce size
        '--exclude-module', 'tkinter',
        '--exclude-module', 'matplotlib',
        '--exclude-module', 'numpy',
    ]
    
    # Remove empty arguments
    pyinstaller_args = [arg for arg in pyinstaller_args if arg]
    
    try:
        print("🚀 Building client executable...")
        PyInstaller.__main__.run(pyinstaller_args)
        
        print(f"✅ Client built: dist/SystemAdmin_{client_name}.exe")
        
        # Cleanup temp files
        try:
            os.remove(config_path)
            os.rmdir(temp_dir)
        except:
            pass
            
        return True
        
    except Exception as e:
        print(f"❌ Build failed: {e}")
        return False

def download_upx():
    """Download UPX packer for compression"""
    print("📦 Downloading UPX for file compression...")
    if not os.path.exists('UPX'):
        os.makedirs('UPX')
        print("ℹ️  Optional: Download UPX from https://upx.github.io/ for better compression")
        print("   Place UPX executable in the UPX/ folder")

def build_client_interactive():
    """Build client with interactive configuration"""
    print("🚀 System Administration Client Builder")
    print("=" * 50)
    print("Purpose: IT administration and system management")
    print("Legal Use: Corporate IT, educational, authorized testing")
    print("=" * 50)
    
    # Check for UPX
    download_upx()
    
    # Get user input
    org_id = input("Enter Organization ID (e.g., org_001): ").strip()
    server_url = input("Enter Server URL (e.g., ws://your-server.com:8080): ").strip()
    client_name = input("Enter Client Name (e.g., PC001): ").strip()
    
    if not all([org_id, server_url, client_name]):
        print("❌ All fields are required!")
        return
    
    # Validate server URL format
    if not server_url.startswith(('ws://', 'wss://')):
        print("❌ Server URL must start with ws:// or wss://")
        return
    
    print(f"\n📋 Build Configuration:")
    print(f"   Organization: {org_id}")
    print(f"   Server: {server_url}")
    print(f"   Client Name: SystemAdmin_{client_name}.exe")
    print(f"   Console: Visible")
    print(f"   Config: Plain JSON")
    
    confirm = input("\n🚀 Proceed with build? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Build cancelled.")
        return
    
    success = build_client(org_id, server_url, client_name)
    
    if success:
        print(f"\n✅ Client created successfully!")
        print(f"📍 File: dist/SystemAdmin_{client_name}.exe")
        print(f"🔧 Features: System monitoring, remote administration")
        print(f"⚖️  Legal: Use only with proper authorization")
        print(f"📚 See README.md for authorized use cases")
    else:
        print("\n❌ Build failed. Check the errors above.")

if __name__ == "__main__":
    # Check if running with command line arguments
    if len(sys.argv) == 4:
        org_id = sys.argv[1]
        server_url = sys.argv[2]
        client_name = sys.argv[3]
        build_client(org_id, server_url, client_name)
    else:
        build_client_interactive()