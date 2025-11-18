#!/usr/bin/env python3
import os
import subprocess
import sys
import platform
import time

def run_command(command, shell=False, capture_output=False):
    """Run a command and return success status"""
    try:
        print(f"   Running: {' '.join(command) if isinstance(command, list) else command}")
        
        if shell and platform.system() == "Windows":
            # Use shell=True on Windows for better command handling
            result = subprocess.run(command, shell=True, check=True, 
                                  capture_output=capture_output, text=True)
        else:
            result = subprocess.run(command, check=True, shell=shell,
                                  capture_output=capture_output, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Command failed: {' '.join(command) if isinstance(command, list) else command}")
        if e.stdout:
            print(f"   stdout: {e.stdout}")
        if e.stderr:
            print(f"   stderr: {e.stderr}")
        return False
    except FileNotFoundError as e:
        print(f"❌ Command not found: {command[0]}")
        return False

def setup_environment():
    print("🚀 Setting up JasecRAT Remote Admin Tool...")
    print("=" * 50)
    
    # Check if we're in the right directory
    current_dir = os.getcwd()
    print(f"📁 Current directory: {current_dir}")
    
    # Check for expected project structure
    expected_dirs = ["backend", "clients", "jasecrat-frontend", "scripts"]
    missing_dirs = [d for d in expected_dirs if not os.path.exists(d)]
    
    if missing_dirs:
        print("❌ Error: Please run this script from the project root directory")
        print("   Expected structure:")
        print("   jasecRAT-remote-admin-tool/")
        print("   ├── backend/")
        print("   ├── clients/")
        print("   ├── jasecrat-frontend/")
        print("   ├── scripts/")
        print("   └── setup_local.py")
        print(f"\n   Missing directories: {missing_dirs}")
        print("\n   Current directory contents:")
        for item in os.listdir('.'):
            print(f"     - {item}")
        return False
    
    print("✅ Correct directory structure found")
    
    # Remove existing venv if it exists and has issues
    if os.path.exists("venv"):
        print("🔄 Removing existing virtual environment...")
        try:
            if platform.system() == "Windows":
                subprocess.run(["rmdir", "/s", "/q", "venv"], shell=True, check=True)
            else:
                subprocess.run(["rm", "-rf", "venv"], check=True)
            time.sleep(2)  # Wait for directory to be fully removed
        except:
            print("⚠️  Could not remove existing venv, continuing...")
    
    # Create virtual environment
    print("📦 Creating virtual environment...")
    if not run_command([sys.executable, "-m", "venv", "venv"]):
        print("❌ Failed to create virtual environment")
        return False
    
    # Wait for venv to be fully created
    time.sleep(3)
    
    # Determine paths based on OS
    if platform.system() == "Windows":
        pip_cmd = os.path.join("venv", "Scripts", "pip.exe")
        python_cmd = os.path.join("venv", "Scripts", "python.exe")
    else:  # Linux/Mac
        pip_cmd = os.path.join("venv", "bin", "pip")
        python_cmd = os.path.join("venv", "bin", "python")
    
    # Check if pip exists in venv
    if not os.path.exists(pip_cmd):
        print(f"❌ pip not found at: {pip_cmd}")
        print("   Trying alternative approach...")
        # Try using python -m pip instead
        pip_cmd = [python_cmd, "-m", "pip"]
    
    # Upgrade pip first
    print("📥 Upgrading pip...")
    if isinstance(pip_cmd, list):
        run_command(pip_cmd + ["install", "--upgrade", "pip"], shell=True)
    else:
        run_command([pip_cmd, "install", "--upgrade", "pip"], shell=True)
    
    # Install backend dependencies
    print("📥 Installing backend dependencies...")
    if os.path.exists("backend/requirements.txt"):
        # Install requirements directly
        if isinstance(pip_cmd, list):
            cmd = pip_cmd + ["install", "-r", "backend/requirements.txt"]
        else:
            cmd = [pip_cmd, "install", "-r", "backend/requirements.txt"]
            
        if not run_command(cmd, shell=True):
            print("❌ Failed to install backend dependencies")
            # Try alternative approach with core dependencies
            print("🔄 Trying alternative installation method...")
            core_backend_deps = [
                "fastapi", "uvicorn", "websockets", "sqlalchemy", 
                "pydantic", "python-multipart", "jinja2"
            ]
            for dep in core_backend_deps:
                if isinstance(pip_cmd, list):
                    run_command(pip_cmd + ["install", dep], shell=True)
                else:
                    run_command([pip_cmd, "install", dep], shell=True)
    else:
        print("❌ backend/requirements.txt not found")
        return False
    
    # Install client dependencies
    print("📥 Installing client dependencies...")
    if os.path.exists("clients/requirements.txt"):
        if isinstance(pip_cmd, list):
            cmd = pip_cmd + ["install", "-r", "clients/requirements.txt"]
        else:
            cmd = [pip_cmd, "install", "-r", "clients/requirements.txt"]
            
        if not run_command(cmd, shell=True):
            print("⚠️  Failed to install some client dependencies, trying basic set...")
            # Install basic dependencies for monitoring features
            client_deps = [
                "websockets", "psutil", "pillow", "pynput", 
                "pyautogui", "opencv-python", "pywin32"
            ]
            for dep in client_deps:
                if isinstance(pip_cmd, list):
                    run_command(pip_cmd + ["install", dep], shell=True)
                else:
                    run_command([pip_cmd, "install", dep], shell=True)
    else:
        print("⚠️  clients/requirements.txt not found, creating basic one...")
        # Create comprehensive requirements for clients
        with open("clients/requirements.txt", "w") as f:
            f.write("""websockets==12.0
psutil==5.9.0
pillow==10.0.0
pynput==1.7.6
pyautogui==0.9.54
opencv-python==4.8.1
pywin32==306; sys_platform == 'win32'
pycryptodome==3.19.0
""")
        if isinstance(pip_cmd, list):
            run_command(pip_cmd + ["install", "-r", "clients/requirements.txt"], shell=True)
        else:
            run_command([pip_cmd, "install", "-r", "clients/requirements.txt"], shell=True)
    
    # Install script dependencies
    print("📥 Installing script dependencies...")
    script_deps = ["pyinstaller", "cryptography"]
    for dep in script_deps:
        if isinstance(pip_cmd, list):
            run_command(pip_cmd + ["install", dep], shell=True)
        else:
            run_command([pip_cmd, "install", dep], shell=True)
    
    print("✅ Python dependencies installed!")
    
    # Setup frontend
    print("🌐 Setting up frontend...")
    if os.path.exists("jasecrat-frontend"):
        if os.path.exists("jasecrat-frontend/package.json"):
            print("📦 Installing frontend dependencies...")
            if not run_command(["npm", "install"], shell=True, capture_output=True):
                print("⚠️  Failed to install frontend dependencies automatically")
                print("   Please run 'npm install' manually in the jasecrat-frontend directory")
        else:
            print("❌ package.json not found in jasecrat-frontend directory")
    else:
        print("❌ jasecrat-frontend directory not found")
    
    print("✅ Setup complete!")
    
    # Show next steps
    print("\n🎯 Next Steps:")
    print("=" * 50)
    
    if platform.system() == "Windows":
        print("1. Activate virtual environment:")
        print("   .\\venv\\Scripts\\activate")
        print("2. Start backend server:")
        print("   cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        print("3. Start frontend (in new terminal):")
        print("   cd jasecrat-frontend && npm run dev")
        print("4. Run client (in new terminal):")
        print("   .\\venv\\Scripts\\activate && cd clients && python main.py")
        print("5. Build client executable:")
        print("   .\\venv\\Scripts\\activate && python scripts\\client_builder.py")
    else:  # Linux/Mac
        print("1. Activate virtual environment:")
        print("   source venv/bin/activate")
        print("2. Start backend server:")
        print("   cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        print("3. Start frontend (in new terminal):")
        print("   cd jasecrat-frontend && npm run dev")
        print("4. Run client (in new terminal):")
        print("   source venv/bin/activate && cd clients && python main.py")
        print("5. Build client executable:")
        print("   source venv/bin/activate && python scripts/client_builder.py")
    
    print("\n🔧 Available Scripts:")
    print("   - client_builder.py: Build client executables")
    print("   - stealth_exe_builder.py: Build stealth clients")
    print("   - simple_test_client.py: Test client functionality")
    print("   - diagnostic_check.py: System diagnostics")
    
    print("\n📁 Project Structure Activated:")
    print("   backend/ - FastAPI server with monitoring endpoints")
    print("   clients/ - Client monitoring applications")
    print("   jasecrat-frontend/ - Vue.js web interface")
    print("   scripts/ - Build and utility scripts")
    print("   UPX/ - Executable compression tool")
    
    return True

def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print(f"❌ Python 3.8+ required. Current: {sys.version}")
        return False
    else:
        print(f"✅ Python {sys.version} - OK")
    
    # Check if Node.js is installed (for frontend)
    try:
        result = subprocess.run(["node", "--version"], check=True, capture_output=True, text=True)
        print(f"✅ Node.js found: {result.stdout.strip()}")
    except:
        print("⚠️  Node.js not found - needed for frontend development")
    
    # Check if npm is installed
    try:
        result = subprocess.run(["npm", "--version"], check=True, capture_output=True, text=True)
        print(f"✅ npm found: {result.stdout.strip()}")
    except:
        print("⚠️  npm not found - needed for frontend development")
    
    # Check for UPX (optional but recommended)
    if os.path.exists("UPX/upx.exe") or os.path.exists("UPX/upx"):
        print("✅ UPX found - executable compression available")
    else:
        print("⚠️  UPX not found - executable compression will be disabled")
    
    return True

def manual_setup_instructions():
    """Provide manual setup instructions if automated setup fails"""
    print("\n📖 MANUAL SETUP INSTRUCTIONS:")
    print("=" * 50)
    print("If the automated setup failed, follow these steps:")
    print()
    print("1. Create virtual environment manually:")
    print("   python -m venv venv")
    print()
    print("2. Activate virtual environment:")
    print("   .\\venv\\Scripts\\activate  # Windows")
    print("   source venv/bin/activate   # Linux/Mac")
    print()
    print("3. Install backend dependencies:")
    print("   pip install fastapi uvicorn websockets sqlalchemy pydantic python-multipart jinja2")
    print()
    print("4. Install client dependencies:")
    print("   pip install websockets psutil pillow pynput pyautogui opencv-python pywin32 pycryptodome")
    print()
    print("5. Install build tools:")
    print("   pip install pyinstaller cryptography")
    print()
    print("6. Install frontend dependencies:")
    print("   cd jasecrat-frontend && npm install")
    print()
    print("7. Start the application:")
    print("   - Backend: cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("   - Frontend: cd jasecrat-frontend && npm run dev")
    print("   - Client: cd clients && python main.py")

def verify_setup():
    """Verify that the setup was successful"""
    print("\n🔍 Verifying setup...")
    
    checks_passed = True
    
    # Check virtual environment
    if not os.path.exists("venv"):
        print("❌ Virtual environment not created")
        checks_passed = False
    else:
        print("✅ Virtual environment created")
    
    # Check backend requirements
    if os.path.exists("backend/requirements.txt"):
        print("✅ Backend requirements file found")
    else:
        print("❌ Backend requirements file missing")
        checks_passed = False
    
    # Check client requirements
    if os.path.exists("clients/requirements.txt"):
        print("✅ Client requirements file found")
    else:
        print("❌ Client requirements file missing")
        checks_passed = False
    
    # Check frontend
    if os.path.exists("jasecrat-frontend/package.json"):
        print("✅ Frontend package.json found")
    else:
        print("❌ Frontend package.json missing")
        checks_passed = False
    
    # Check scripts
    if os.path.exists("scripts/client_builder.py"):
        print("✅ Build scripts found")
    else:
        print("❌ Build scripts missing")
        checks_passed = False
    
    return checks_passed

if __name__ == "__main__":
    print("JasecRAT Remote Admin Tool - Development Setup")
    print("=" * 50)
    
    if check_prerequisites():
        success = setup_environment()
        if success:
            verify_setup()
            print("\n🎉 Setup completed successfully!")
            print("💡 The project structure is now ready for development")
            print("📚 Check README.md for detailed usage instructions")
        else:
            print("\n💥 Automated setup failed.")
            manual_setup_instructions()
            sys.exit(1)
    else:
        print("\n❌ Prerequisites not met. Please install required tools.")
        sys.exit(1)