"""
Tests for main.py module.
Tests the complete pipeline integration.
"""

import unittest
import os
import tempfile
import shutil
from test_utils import create_test_audio, create_test_melody, cleanup_test_files

# Import the module under test
from main import HumToMusicPipeline, get_instrument_info


class TestHumToMusicPipeline(unittest.TestCase):
    """Test cases for HumToMusicPipeline class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.pipeline = HumToMusicPipeline(sample_rate=22050)
        self.test_files = []
        self.test_dirs = []
    
    def tearDown(self):
        """Clean up after tests."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                os.unlink(file_path)
        
        for dir_path in self.test_dirs:
            if os.path.exists(dir_path):
                shutil.rmtree(dir_path)
        
        cleanup_test_files()
    
    def test_init(self):
        """Test HumToMusicPipeline initialization."""
        pipeline = HumToMusicPipeline()
        self.assertIsNotNone(pipeline.pitch_converter)
        self.assertIsNotNone(pipeline.synthesizer)
        
        # Test custom parameters
        pipeline_custom = HumToMusicPipeline(
            sample_rate=44100, 
            soundfont_path="test.sf2"
        )
        self.assertEqual(pipeline_custom.pitch_converter.sample_rate, 44100)
    
    def test_process_humming_complete_pipeline(self):
        """Test the complete pipeline from audio to synthesized output."""
        # Create test audio
        test_audio = create_test_audio(frequency=440, duration=2.0)
        self.test_files.append(test_audio)
        
        # Create output directory
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        # Process the humming
        result = self.pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            confidence_threshold=0.3,
            instrument_program=0,
            use_fluidsynth=False  # Use pretty_midi to avoid FluidSynth dependency
        )
        
        # Verify success
        self.assertTrue(result.get("success", False))
        self.assertIn("midi_path", result)
        self.assertIn("audio_path", result)
        
        # Verify files exist
        self.assertTrue(os.path.exists(result["midi_path"]))
        self.assertTrue(os.path.exists(result["audio_path"]))
        
        # Verify file extensions
        self.assertTrue(result["midi_path"].endswith(".mid"))
        self.assertTrue(result["audio_path"].endswith(".wav"))
    
    def test_process_humming_melody(self):
        """Test pipeline with a melody instead of single tone."""
        # Create test melody
        frequencies = [440, 494, 523, 587]  # A4, B4, C5, D5
        test_audio = create_test_melody(frequencies, note_duration=0.5)
        self.test_files.append(test_audio)
        
        # Create output directory
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        # Process the melody
        result = self.pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            confidence_threshold=0.3,
            use_fluidsynth=False
        )
        
        # Verify success
        self.assertTrue(result.get("success", False))
        self.assertTrue(os.path.exists(result["midi_path"]))
        self.assertTrue(os.path.exists(result["audio_path"]))
    
    def test_process_humming_different_instruments(self):
        """Test pipeline with different instruments."""
        test_audio = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_audio)
        
        instruments = [0, 24, 40, 73]  # Piano, Guitar, Violin, Flute
        
        for instrument in instruments:
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            result = self.pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                instrument_program=instrument,
                use_fluidsynth=False
            )
            
            self.assertTrue(result.get("success", False))
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))
    
    def test_process_humming_invalid_input(self):
        """Test pipeline with invalid input file."""
        invalid_file = "nonexistent.wav"
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        result = self.pipeline.process_humming(
            input_audio_path=invalid_file,
            output_dir=output_dir
        )
        
        # Should return error
        self.assertFalse(result.get("success", False))
        self.assertIn("error", result)
    
    def test_process_humming_confidence_thresholds(self):
        """Test pipeline with different confidence thresholds."""
        test_audio = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_audio)
        
        confidence_levels = [0.1, 0.5, 0.9]
        
        for confidence in confidence_levels:
            output_dir = tempfile.mkdtemp()
            self.test_dirs.append(output_dir)
            
            result = self.pipeline.process_humming(
                input_audio_path=test_audio,
                output_dir=output_dir,
                confidence_threshold=confidence,
                use_fluidsynth=False
            )
            
            # Should succeed regardless of confidence threshold
            # (though higher thresholds might produce less notes)
            self.assertTrue(result.get("success", False))
    
    def test_process_humming_output_directory_creation(self):
        """Test that output directories are created automatically."""
        test_audio = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_audio)
        
        # Use non-existent nested directory
        base_dir = tempfile.mkdtemp()
        output_dir = os.path.join(base_dir, "nested", "output")
        self.test_dirs.append(base_dir)
        
        result = self.pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            use_fluidsynth=False
        )
        
        # Should succeed and create directories
        self.assertTrue(result.get("success", False))
        self.assertTrue(os.path.exists(output_dir))
    
    def test_get_instrument_info(self):
        """Test the instrument information function."""
        instruments = get_instrument_info()
        
        # Should be a dictionary
        self.assertIsInstance(instruments, dict)
        
        # Should contain expected instruments
        expected_instruments = [0, 1, 24, 25, 40, 41, 42, 56, 57, 73, 74]
        for instrument_id in expected_instruments:
            self.assertIn(instrument_id, instruments)
            self.assertIsInstance(instruments[instrument_id], str)
        
        # Check specific instruments
        self.assertEqual(instruments[0], "Acoustic Grand Piano")
        self.assertEqual(instruments[40], "Violin")
        self.assertEqual(instruments[73], "Flute")
    
    def test_pipeline_with_custom_output_names(self):
        """Test that output files are named correctly based on input."""
        test_audio = create_test_audio(frequency=440, duration=1.0)
        
        # Create a named input file
        input_dir = tempfile.mkdtemp()
        input_file = os.path.join(input_dir, "my_humming.wav")
        shutil.copy(test_audio, input_file)
        
        self.test_files.extend([test_audio, input_file])
        self.test_dirs.append(input_dir)
        
        # Create output directory
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        # Process
        result = self.pipeline.process_humming(
            input_audio_path=input_file,
            output_dir=output_dir,
            use_fluidsynth=False
        )
        
        # Verify file names
        self.assertTrue(result.get("success", False))
        
        expected_midi = os.path.join(output_dir, "my_humming.mid")
        expected_audio = os.path.join(output_dir, "my_humming_synthesized.wav")
        
        self.assertEqual(result["midi_path"], expected_midi)
        self.assertEqual(result["audio_path"], expected_audio)
        self.assertTrue(os.path.exists(expected_midi))
        self.assertTrue(os.path.exists(expected_audio))
    
    def test_pipeline_error_handling(self):
        """Test pipeline error handling with problematic input."""
        # Create a very short audio file that might cause issues
        test_audio = create_test_audio(frequency=440, duration=0.1)  # Very short
        self.test_files.append(test_audio)
        
        output_dir = tempfile.mkdtemp()
        self.test_dirs.append(output_dir)
        
        # This might succeed or fail depending on the audio processing
        # The important thing is that it handles errors gracefully
        result = self.pipeline.process_humming(
            input_audio_path=test_audio,
            output_dir=output_dir,
            use_fluidsynth=False
        )
        
        # Should either succeed or fail gracefully with error message
        if not result.get("success", False):
            self.assertIn("error", result)
            self.assertIsInstance(result["error"], str)
        else:
            # If it succeeds, files should exist
            self.assertTrue(os.path.exists(result["midi_path"]))
            self.assertTrue(os.path.exists(result["audio_path"]))


if __name__ == '__main__':
    unittest.main()
