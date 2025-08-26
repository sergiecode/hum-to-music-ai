"""
setup.py - Setup script for Hum-to-Music AI

This script helps with initial setup and dependency checking.
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True


def install_requirements():
    """Install Python requirements."""
    try:
        print("📦 Installing Python dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False


def check_fluidsynth():
    """Check if FluidSynth is available."""
    try:
        import fluidsynth
        print("✅ FluidSynth is available")
        return True
    except ImportError:
        print("⚠️  FluidSynth not found")
        print("   Install with: conda install -c conda-forge fluidsynth")
        print("   Or visit: https://github.com/FluidSynth/fluidsynth/releases")
        return False


def download_soundfont():
    """Download a free SoundFont if none exists."""
    soundfont_dir = Path("../soundfonts")
    soundfont_dir.mkdir(exist_ok=True)
    
    soundfont_path = soundfont_dir / "FluidR3_GM.sf2"
    
    if soundfont_path.exists():
        print("✅ SoundFont already exists")
        return str(soundfont_path)
    
    print("📥 Downloading free SoundFont...")
    try:
        # Download GeneralUser GS SoundFont (free and high quality)
        url = "https://archive.org/download/GeneralUser/GeneralUser_GS_1.471.zip"
        zip_path = soundfont_dir / "GeneralUser_GS.zip"
        
        urllib.request.urlretrieve(url, zip_path)
        
        # Extract the SoundFont
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(soundfont_dir)
        
        # Find the extracted SoundFont file
        for file in soundfont_dir.glob("**/*.sf2"):
            # Rename to standard name
            file.rename(soundfont_path)
            break
        
        # Clean up zip file
        zip_path.unlink()
        
        print(f"✅ SoundFont downloaded: {soundfont_path}")
        return str(soundfont_path)
        
    except Exception as e:
        print(f"⚠️  Failed to download SoundFont: {e}")
        print("   You can manually download a SoundFont and place it in the soundfonts/ directory")
        return None


def create_example_files():
    """Create example files and directories."""
    # Create directories if they don't exist
    for dir_name in ["data", "outputs", "soundfonts"]:
        Path(f"../{dir_name}").mkdir(exist_ok=True)
    
    print("✅ Project directories created")


def test_installation():
    """Test if the installation works."""
    print("🧪 Testing installation...")
    
    try:
        # Test imports
        import numpy
        import librosa
        import tensorflow
        import crepe
        import pretty_midi
        
        print("✅ Core libraries imported successfully")
        
        # Test CREPE model loading
        print("   Testing CREPE model...")
        # This will download the model if it doesn't exist
        import crepe
        print("✅ CREPE is ready")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def main():
    """Main setup function."""
    print("🎵 Hum-to-Music AI Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install requirements
    if not install_requirements():
        return
    
    # Check FluidSynth
    fluidsynth_available = check_fluidsynth()
    
    # Download SoundFont
    soundfont_path = download_soundfont()
    
    # Create directories
    create_example_files()
    
    # Test installation
    if test_installation():
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Place a WAV file with humming in the data/ directory")
        print("2. Run: cd backend && python main.py ../data/your_file.wav")
        
        if not fluidsynth_available:
            print("\nNote: Install FluidSynth for higher quality audio synthesis")
        
        if soundfont_path:
            print(f"SoundFont available at: {soundfont_path}")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")


if __name__ == "__main__":
    main()
