"""
Quick validation script to check if Hum-to-Music AI is working correctly.
This script performs essential checks without heavy dependencies.
"""

import os
import sys
import subprocess
import tempfile
import shutil


def check_python_version():
    """Check Python version compatibility."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✅ Python {version.major}.{version.minor} is compatible")
    return True


def check_backend_files():
    """Check if all backend files exist."""
    backend_dir = os.path.join(os.path.dirname(__file__), '..', 'backend')
    required_files = ['main.py', 'pitch2midi.py', 'synth.py', 'config.py']
    
    all_exist = True
    for filename in required_files:
        filepath = os.path.join(backend_dir, filename)
        if os.path.exists(filepath):
            print(f"✅ {filename}")
        else:
            print(f"❌ {filename} missing")
            all_exist = False
    
    return all_exist


def check_dependencies():
    """Check if core dependencies are available."""
    dependencies = [
        ('numpy', 'NumPy for numerical operations'),
        ('soundfile', 'SoundFile for audio I/O'),
        ('scipy', 'SciPy for scientific computing'),
        ('pretty_midi', 'Pretty MIDI for MIDI processing'),
    ]
    
    available = []
    missing = []
    
    for module, description in dependencies:
        try:
            __import__(module)
            print(f"✅ {module} - {description}")
            available.append(module)
        except ImportError:
            print(f"❌ {module} - {description}")
            missing.append(module)
    
    # Check optional AI dependencies
    ai_deps = [
        ('tensorflow', 'TensorFlow for AI'),
        ('crepe', 'CREPE for pitch detection'),
    ]
    
    ai_available = []
    for module, description in ai_deps:
        try:
            __import__(module)
            print(f"✅ {module} - {description}")
            ai_available.append(module)
        except ImportError:
            print(f"⚠️  {module} - {description} (optional, install for full functionality)")
    
    return len(missing) == 0, missing, len(ai_available) > 0


def test_basic_functionality():
    """Test basic command-line functionality."""
    backend_dir = os.path.join(os.path.dirname(__file__), '..', 'backend')
    
    # Test help command
    try:
        result = subprocess.run(
            [sys.executable, 'main.py', '--help'],
            cwd=backend_dir,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ Help command works")
            return True
        else:
            print("❌ Help command failed")
            return False
    except Exception as e:
        print(f"❌ Command test failed: {e}")
        return False


def main():
    """Run validation checks."""
    print("🎵 Hum-to-Music AI Validation")
    print("=" * 40)
    
    # Check Python version
    print("\n📋 Checking Python version...")
    if not check_python_version():
        return False
    
    # Check backend files
    print("\n📁 Checking backend files...")
    if not check_backend_files():
        print("❌ Some backend files are missing!")
        return False
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    deps_ok, missing, ai_available = check_dependencies()
    
    if not deps_ok:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    if not ai_available:
        print("\n⚠️  AI dependencies not fully available.")
        print("Some features may not work. Install with:")
        print("pip install tensorflow crepe")
    
    # Test basic functionality
    print("\n🧪 Testing basic functionality...")
    if not test_basic_functionality():
        return False
    
    # Success!
    print("\n🎉 Validation successful!")
    
    if ai_available:
        print("✅ Full functionality available")
    else:
        print("⚠️  Limited functionality (AI dependencies missing)")
    
    print("\n🚀 Ready to use! Try:")
    print("cd backend")
    print("python main.py --help")
    print("python main.py ../data/your_humming.wav")
    
    return True


if __name__ == "__main__":
    success = main()
    if not success:
        print("\n🔧 Please fix the issues above before proceeding.")
        sys.exit(1)
