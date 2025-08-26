"""
Integration tests for the complete Hum-to-Music AI system.
Tests end-to-end functionality and real-world scenarios.
"""

import unittest
import os
import tempfile
import shutil
import time
import numpy as np
import soundfile as sf
from test_utils import create_test_audio, create_test_melody, cleanup_test_files

# Import modules under test
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    from main import HumToMusicPipeline
    from pitch2midi import HummingToMIDI
    from synth import MIDISynthesizer
    from config import get_config
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some imports failed: {e}")
    IMPORTS_AVAILABLE = False


@unittest.skipUnless(IMPORTS_AVAILABLE, "Required modules not available")
class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_files = []
        self.test_dirs = []
    
    def tearDown(self):
        """Clean up after tests."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except:
                    pass
        
        for dir_path in self.test_dirs:
            if os.path.exists(dir_path):
                try:
                    shutil.rmtree(dir_path)
                except:
                    pass
        
        cleanup_test_files()
    
    def test_complete_pipeline_performance(self):
        """Test the complete pipeline performance with timing."""
        # Create test audio
        test_audio = create_test_audio(frequency=440, duration=3.0)
        self.test_files.append(test_audio)
        
        # Create output directory
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        # Initialize pipeline
        pipeline = HumToMusicPipeline(sample_rate=22050)
        
        # Time the complete process
        start_time = time.time()
        
        result = pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            confidence_threshold=0.4,
            use_fluidsynth=False
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Verify success
        self.assertTrue(result.get("success", False))
        
        # Check processing time is reasonable (should be under 30 seconds for 3s audio)
        self.assertLess(processing_time, 30.0)
        
        # Verify output quality
        self.assertTrue(os.path.exists(result["midi_path"]))
        self.assertTrue(os.path.exists(result["audio_path"]))
        
        # Check audio file properties
        audio, sr = sf.read(result["audio_path"])
        self.assertGreater(len(audio), 0)
        self.assertEqual(sr, 44100)  # Default synthesis sample rate
    
    def test_multiple_qualities_comparison(self):
        """Test different quality settings and compare results."""
        # Create test melody
        frequencies = [440, 494, 523, 587, 659]  # A4, B4, C5, D5, E5
        test_audio = create_test_melody(frequencies, note_duration=0.6)
        self.test_files.append(test_audio)
        
        results = {}
        processing_times = {}
        
        for quality in ["fast", "balanced"]:  # Skip high_quality to keep tests fast
            print(f"Testing {quality} quality...")
            
            # Create separate output directory for each quality
            output_dir = tempfile.mkdtemp(suffix=f"_{quality}")
            self.test_dirs.append(output_dir)
            
            # Get quality configuration
            config = get_config(quality)
            
            # Initialize pipeline with quality settings
            pipeline = HumToMusicPipeline(sample_rate=config["audio"]["sample_rate"])
            
            # Time the process
            start_time = time.time()
            
            result = pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                confidence_threshold=config["audio"]["confidence_threshold"],
                use_fluidsynth=False
            )
            
            processing_time = time.time() - start_time
            
            # Store results
            results[quality] = result
            processing_times[quality] = processing_time
            
            # Verify success
            self.assertTrue(result.get("success", False))
        
        # Fast should be faster than balanced
        self.assertLess(processing_times["fast"], processing_times["balanced"])
        
        # Both should produce valid outputs
        for quality in ["fast", "balanced"]:
            result = results[quality]
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))
    
    def test_various_instruments_integration(self):
        """Test pipeline with various instruments."""
        # Create test audio
        test_audio = create_test_audio(frequency=523, duration=2.0)  # C5
        self.test_files.append(test_audio)
        
        # Test different instruments
        instruments_to_test = [
            (0, "piano"),
            (24, "guitar"),
            (40, "violin"),
            (73, "flute")
        ]
        
        pipeline = HumToMusicPipeline()
        
        for instrument_id, instrument_name in instruments_to_test:
            print(f"Testing {instrument_name} (ID: {instrument_id})...")
            
            output_dir = tempfile.mkdtemp(suffix=f"_{instrument_name}")
            self.test_dirs.append(output_dir)
            
            result = pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                instrument_program=instrument_id,
                use_fluidsynth=False
            )
            
            # Verify success
            self.assertTrue(result.get("success", False), 
                          f"Failed for instrument {instrument_name}")
            
            # Verify files exist
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))
            
            # Load and verify audio has content
            audio, sr = sf.read(result["audio_path"])
            self.assertGreater(len(audio), 0)
            self.assertTrue(np.any(audio != 0))  # Should have non-zero audio
    
    def test_edge_case_audio_files(self):
        """Test pipeline with edge case audio files."""
        pipeline = HumToMusicPipeline()
        
        # Test very short audio
        short_audio = create_test_audio(frequency=440, duration=0.2)
        self.test_files.append(short_audio)
        
        output_dir = tempfile.mkdtemp(suffix="_short")
        self.test_dirs.append(output_dir)
        
        result = pipeline.process_humming(
            input_audio_path=short_audio,
            output_dir=output_dir,
            confidence_threshold=0.3,
            use_fluidsynth=False
        )
        
        # Should handle gracefully (might succeed or fail, but shouldn't crash)
        if result.get("success", False):
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))
        else:
            self.assertIn("error", result)
        
        # Test very quiet audio
        quiet_audio = create_test_audio(frequency=440, duration=1.0)
        
        # Make it very quiet
        audio_data, sr = sf.read(quiet_audio)
        quiet_audio_data = audio_data * 0.01  # Very quiet
        
        quiet_file = tempfile.mktemp(suffix='.wav')
        sf.write(quiet_file, quiet_audio_data, sr)
        self.test_files.append(quiet_file)
        
        output_dir = tempfile.mkdtemp(suffix="_quiet")
        self.test_dirs.append(output_dir)
        
        result = pipeline.process_humming(
            input_audio_path=quiet_file,
            output_dir=output_dir,
            confidence_threshold=0.2,  # Lower threshold for quiet audio
            use_fluidsynth=False
        )
        
        # Should handle gracefully
        if result.get("success", False):
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))
    
    def test_concurrent_processing(self):
        """Test processing multiple files concurrently."""
        import threading
        import queue
        
        # Create multiple test files
        test_files = []
        for i, freq in enumerate([440, 494, 523]):
            test_file = create_test_audio(frequency=freq, duration=1.0)
            self.test_files.append(test_file)
            test_files.append((test_file, f"test_{i}"))
        
        # Result queue
        results_queue = queue.Queue()
        
        def process_file(file_info):
            file_path, name = file_info
            pipeline = HumToMusicPipeline()
            
            output_dir = tempfile.mkdtemp(suffix=f"_{name}")
            self.test_dirs.append(output_dir)
            
            result = pipeline.process_humming(
                input_audio_path=file_path,
                output_dir=output_dir,
                use_fluidsynth=False
            )
            
            results_queue.put((name, result))
        
        # Start threads
        threads = []
        for file_info in test_files:
            thread = threading.Thread(target=process_file, args=(file_info,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join(timeout=60)  # 60 second timeout
        
        # Check results
        results = {}
        while not results_queue.empty():
            name, result = results_queue.get()
            results[name] = result
        
        # All should succeed
        self.assertEqual(len(results), len(test_files))
        for name, result in results.items():
            self.assertTrue(result.get("success", False), 
                          f"Concurrent processing failed for {name}")
    
    def test_memory_usage(self):
        """Test memory usage with larger files."""
        import psutil
        import gc
        
        # Get initial memory usage
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create larger test file
        test_audio = create_test_audio(frequency=440, duration=10.0)  # 10 seconds
        self.test_files.append(test_audio)
        
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        pipeline = HumToMusicPipeline()
        
        # Process the file
        result = pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            use_fluidsynth=False
        )
        
        # Force garbage collection
        gc.collect()
        
        # Check memory usage
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 500MB for 10s audio)
        self.assertLess(memory_increase, 500, 
                       f"Memory usage increased by {memory_increase:.2f} MB")
        
        # Verify processing succeeded
        self.assertTrue(result.get("success", False))
    
    def test_file_cleanup(self):
        """Test that temporary files are cleaned up properly."""
        test_audio = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_audio)
        
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        pipeline = HumToMusicPipeline()
        
        # Count files before processing
        initial_files = set()
        for root, dirs, files in os.walk(tempfile.gettempdir()):
            for file in files:
                initial_files.add(os.path.join(root, file))
        
        # Process file
        result = pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            use_fluidsynth=False
        )
        
        self.assertTrue(result.get("success", False))
        
        # Count files after processing
        final_files = set()
        for root, dirs, files in os.walk(tempfile.gettempdir()):
            for file in files:
                final_files.add(os.path.join(root, file))
        
        # Should not have created excessive temporary files
        new_files = final_files - initial_files
        # Allow some temporary files but not too many
        self.assertLess(len(new_files), 20, 
                       f"Created {len(new_files)} temporary files")


if __name__ == '__main__':
    unittest.main()
