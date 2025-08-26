"""
Simple test runner that works without imports.
Tests the application by running actual commands and checking outputs.
"""

import os
import sys
import subprocess
import tempfile
import shutil
import time
import wave
import struct
import math


class SystemTester:
    """Test the system by running actual commands."""
    
    def __init__(self):
        self.test_files = []
        self.test_dirs = []
        self.backend_dir = os.path.join(os.path.dirname(__file__), '..', 'backend')
        self.success_count = 0
        self.total_count = 0
    
    def cleanup(self):
        """Clean up test files."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except Exception:
                    pass
        
        for dir_path in self.test_dirs:
            if os.path.exists(dir_path):
                try:
                    shutil.rmtree(dir_path)
                except Exception:
                    pass
    
    def create_test_wav(self, frequency=440, duration=2.0, filename=None):
        """Create a simple WAV file for testing."""
        if filename is None:
            fd, filename = tempfile.mkstemp(suffix='.wav')
            os.close(fd)
        
        sample_rate = 22050
        num_samples = int(duration * sample_rate)
        
        # Generate sine wave
        samples = []
        for i in range(num_samples):
            t = i / sample_rate
            sample = int(16384 * math.sin(2 * math.pi * frequency * t))
            samples.append(sample)
        
        # Write WAV file
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            
            for sample in samples:
                wav_file.writeframes(struct.pack('<h', sample))
        
        self.test_files.append(filename)
        return filename
    
    def run_test(self, test_name, test_func):
        """Run a single test and track results."""
        print(f"🧪 {test_name}...")
        self.total_count += 1
        
        try:
            success = test_func()
            if success:
                print(f"   ✅ PASSED")
                self.success_count += 1
            else:
                print(f"   ❌ FAILED")
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
    
    def test_python_imports(self):
        """Test that Python can import the required modules."""
        try:
            # Test basic imports
            import numpy
            import scipy
            import soundfile
            
            print("   📦 Core dependencies available")
            
            # Test if CREPE/TensorFlow are available
            try:
                import tensorflow
                import crepe
                print("   🧠 AI dependencies available")
            except ImportError:
                print("   ⚠️  AI dependencies not fully available (install will be needed)")
            
            # Test pretty_midi
            try:
                import pretty_midi
                print("   🎼 MIDI dependencies available")
            except ImportError:
                print("   ⚠️  MIDI dependencies not available")
            
            return True
            
        except ImportError as e:
            print(f"   ❌ Missing dependency: {e}")
            return False
    
    def test_backend_files_exist(self):
        """Test that all backend files exist."""
        required_files = [
            'main.py',
            'pitch2midi.py',
            'synth.py',
            'config.py'
        ]
        
        all_exist = True
        for filename in required_files:
            filepath = os.path.join(self.backend_dir, filename)
            if os.path.exists(filepath):
                print(f"   ✅ {filename} exists")
            else:
                print(f"   ❌ {filename} missing")
                all_exist = False
        
        return all_exist
    
    def test_python_syntax(self):
        """Test that Python files have valid syntax."""
        python_files = [
            'main.py',
            'pitch2midi.py',
            'synth.py',
            'config.py'
        ]
        
        all_valid = True
        for filename in python_files:
            filepath = os.path.join(self.backend_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        code = f.read()
                    compile(code, filepath, 'exec')
                    print(f"   ✅ {filename} syntax OK")
                except SyntaxError as e:
                    print(f"   ❌ {filename} syntax error: {e}")
                    all_valid = False
                except Exception as e:
                    print(f"   ⚠️  {filename} could not be checked: {e}")
            else:
                all_valid = False
        
        return all_valid
    
    def test_help_command(self):
        """Test that main.py shows help."""
        try:
            cmd = [sys.executable, 'main.py', '--help']
            result = subprocess.run(
                cmd, 
                cwd=self.backend_dir,
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            if result.returncode == 0 and 'usage:' in result.stdout.lower():
                print("   ✅ Help command works")
                return True
            else:
                print("   ❌ Help command failed")
                return False
                
        except Exception as e:
            print(f"   ❌ Help command error: {e}")
            return False
    
    def test_list_instruments(self):
        """Test listing instruments."""
        try:
            cmd = [sys.executable, 'main.py', '--list-instruments']
            result = subprocess.run(
                cmd,
                cwd=self.backend_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and 'piano' in result.stdout.lower():
                print("   ✅ List instruments works")
                return True
            else:
                print("   ❌ List instruments failed")
                return False
                
        except Exception as e:
            print(f"   ❌ List instruments error: {e}")
            return False
    
    def test_basic_pipeline(self):
        """Test the basic pipeline with a simple audio file."""
        # Create test audio
        test_audio = self.create_test_wav(frequency=440, duration=1.0)
        
        # Create output directory
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        try:
            # Run the pipeline
            cmd = [
                sys.executable, 'main.py',
                test_audio,
                '--output', output_dir,
                '--confidence', '0.3',
                '--no-fluidsynth'  # Use pretty_midi to avoid FluidSynth dependency
            ]
            
            print(f"   Running: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=self.backend_dir,
                capture_output=True,
                text=True,
                timeout=120  # 2 minutes timeout
            )
            
            print(f"   Return code: {result.returncode}")
            
            if result.returncode == 0:
                # Check if output files were created
                base_name = os.path.splitext(os.path.basename(test_audio))[0]
                midi_file = os.path.join(output_dir, f"{base_name}.mid")
                audio_file = os.path.join(output_dir, f"{base_name}_synthesized.wav")
                
                midi_exists = os.path.exists(midi_file)
                audio_exists = os.path.exists(audio_file)
                
                if midi_exists and audio_exists:
                    print("   ✅ Pipeline completed successfully")
                    print(f"   📁 MIDI file: {os.path.exists(midi_file)}")
                    print(f"   📁 Audio file: {os.path.exists(audio_file)}")
                    return True
                else:
                    print(f"   ❌ Output files missing (MIDI: {midi_exists}, Audio: {audio_exists})")
                    return False
            else:
                print(f"   ❌ Pipeline failed with return code {result.returncode}")
                if result.stdout:
                    print(f"   📤 STDOUT: {result.stdout}")
                if result.stderr:
                    print(f"   📤 STDERR: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("   ❌ Pipeline timed out")
            return False
        except Exception as e:
            print(f"   ❌ Pipeline error: {e}")
            return False
    
    def test_different_instruments(self):
        """Test pipeline with different instruments."""
        # Create test audio
        test_audio = self.create_test_wav(frequency=523, duration=0.5)  # Short test
        
        instruments = [0, 24, 40]  # Piano, Guitar, Violin
        
        for instrument in instruments:
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            try:
                cmd = [
                    sys.executable, 'main.py',
                    test_audio,
                    '--output', output_dir,
                    '--instrument', str(instrument),
                    '--no-fluidsynth'
                ]
                
                result = subprocess.run(
                    cmd,
                    cwd=self.backend_dir,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode != 0:
                    print(f"   ❌ Instrument {instrument} failed")
                    return False
            
            except Exception as e:
                print(f"   ❌ Instrument {instrument} error: {e}")
                return False
        
        print("   ✅ Multiple instruments work")
        return True
    
    def test_error_handling(self):
        """Test error handling with invalid inputs."""
        # Test non-existent file
        try:
            cmd = [sys.executable, 'main.py', 'nonexistent.wav']
            result = subprocess.run(
                cmd,
                cwd=self.backend_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Should fail gracefully (non-zero return code but no crash)
            if result.returncode != 0:
                print("   ✅ Error handling works for invalid files")
                return True
            else:
                print("   ❌ Should have failed with invalid file")
                return False
                
        except Exception as e:
            print(f"   ❌ Error handling test failed: {e}")
            return False
    
    def run_all_tests(self):
        """Run all system tests."""
        print("🎵 Hum-to-Music AI System Tests")
        print("=" * 50)
        
        try:
            # Basic environment tests
            self.run_test("Python imports", self.test_python_imports)
            self.run_test("Backend files exist", self.test_backend_files_exist)
            self.run_test("Python syntax check", self.test_python_syntax)
            
            # Command-line interface tests
            self.run_test("Help command", self.test_help_command)
            self.run_test("List instruments", self.test_list_instruments)
            
            # Pipeline functionality tests
            self.run_test("Basic pipeline", self.test_basic_pipeline)
            self.run_test("Different instruments", self.test_different_instruments)
            
            # Error handling tests
            self.run_test("Error handling", self.test_error_handling)
            
        finally:
            self.cleanup()
        
        # Print summary
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.success_count}/{self.total_count} passed")
        
        if self.success_count == self.total_count:
            print("🎉 All tests passed! The application is working correctly.")
            return True
        else:
            failed = self.total_count - self.success_count
            print(f"❌ {failed} test(s) failed. Please check the issues above.")
            return False


def main():
    """Run system tests."""
    tester = SystemTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n✅ System is ready for use!")
        print("\n🚀 Next steps:")
        print("1. Place a WAV file with humming in the data/ directory")
        print("2. Run: cd backend && python main.py ../data/your_file.wav")
    else:
        print("\n🔧 Please fix the issues above before using the application.")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
