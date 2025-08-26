"""
Tests for synth.py module.
Tests MIDI synthesis functionality.
"""

import unittest
import os
import tempfile
import numpy as np
import pretty_midi
import soundfile as sf
from test_utils import cleanup_test_files

# Import the module under test
from synth import MIDISynthesizer


class TestMIDISynthesizer(unittest.TestCase):
    """Test cases for MIDISynthesizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.synthesizer = MIDISynthesizer(sample_rate=44100)
        self.test_files = []
    
    def tearDown(self):
        """Clean up after tests."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                os.unlink(file_path)
        cleanup_test_files()
    
    def create_test_midi(self, notes=None, filename=None):
        """Create a test MIDI file with specified notes."""
        if notes is None:
            notes = [(60, 0.0, 1.0), (64, 1.0, 2.0), (67, 2.0, 3.0)]  # C, E, G
        
        pm = pretty_midi.PrettyMIDI()
        instrument = pretty_midi.Instrument(program=0)  # Piano
        
        for pitch, start, end in notes:
            note = pretty_midi.Note(
                velocity=80,
                pitch=pitch,
                start=start,
                end=end
            )
            instrument.notes.append(note)
        
        pm.instruments.append(instrument)
        
        if filename is None:
            fd, filename = tempfile.mkstemp(suffix='.mid')
            os.close(fd)
        
        pm.write(filename)
        self.test_files.append(filename)
        return filename
    
    def test_init(self):
        """Test MIDISynthesizer initialization."""
        synth = MIDISynthesizer()
        self.assertEqual(synth.sample_rate, 44100)
        
        # Test custom parameters
        synth_custom = MIDISynthesizer(sample_rate=48000, soundfont_path="test.sf2")
        self.assertEqual(synth_custom.sample_rate, 48000)
        self.assertEqual(synth_custom.soundfont_path, "test.sf2")
    
    def test_synthesize_midi_pretty(self):
        """Test MIDI synthesis using pretty_midi."""
        # Create test MIDI
        midi_file = self.create_test_midi()
        
        # Create output file
        output_file = tempfile.mktemp(suffix='.wav')
        self.test_files.append(output_file)
        
        # Synthesize
        result_path = self.synthesizer.synthesize_midi_pretty(midi_file, output_file)
        
        # Verify output
        self.assertEqual(result_path, output_file)
        self.assertTrue(os.path.exists(output_file))
        
        # Load and verify audio
        audio, sr = sf.read(output_file)
        self.assertEqual(sr, 44100)
        self.assertGreater(len(audio), 0)
        self.assertTrue(np.any(audio != 0))  # Should have non-zero audio
    
    def test_synthesize_midi_pretty_empty_midi(self):
        """Test synthesis with empty MIDI file."""
        # Create empty MIDI
        pm = pretty_midi.PrettyMIDI()
        instrument = pretty_midi.Instrument(program=0)
        pm.instruments.append(instrument)
        
        midi_file = tempfile.mktemp(suffix='.mid')
        pm.write(midi_file)
        self.test_files.append(midi_file)
        
        # Create output file
        output_file = tempfile.mktemp(suffix='.wav')
        self.test_files.append(output_file)
        
        # Synthesize
        result_path = self.synthesizer.synthesize_midi_pretty(midi_file, output_file)
        
        # Should still create a file (silent audio)
        self.assertTrue(os.path.exists(output_file))
    
    def test_synthesize_midi_fallback(self):
        """Test that synthesize_midi falls back to pretty_midi when FluidSynth unavailable."""
        # Create test MIDI
        midi_file = self.create_test_midi()
        
        # Create output file
        output_file = tempfile.mktemp(suffix='.wav')
        self.test_files.append(output_file)
        
        # Force fallback by using pretty_midi synthesis
        result_path = self.synthesizer.synthesize_midi(
            midi_file, output_file, use_fluidsynth=False
        )
        
        # Verify output
        self.assertEqual(result_path, output_file)
        self.assertTrue(os.path.exists(output_file))
    
    def test_synthesize_midi_invalid_file(self):
        """Test synthesis with invalid MIDI file."""
        invalid_file = "nonexistent.mid"
        output_file = tempfile.mktemp(suffix='.wav')
        self.test_files.append(output_file)
        
        with self.assertRaises(FileNotFoundError):
            self.synthesizer.synthesize_midi(invalid_file, output_file)
    
    def test_different_instruments(self):
        """Test synthesis with different MIDI instruments."""
        instruments = [0, 24, 40, 73]  # Piano, Guitar, Violin, Flute
        
        for instrument_program in instruments:
            # Create MIDI with specific instrument
            pm = pretty_midi.PrettyMIDI()
            instrument = pretty_midi.Instrument(program=instrument_program)
            
            # Add a simple note
            note = pretty_midi.Note(
                velocity=80,
                pitch=60,  # C4
                start=0.0,
                end=1.0
            )
            instrument.notes.append(note)
            pm.instruments.append(instrument)
            
            # Save MIDI
            midi_file = tempfile.mktemp(suffix='.mid')
            pm.write(midi_file)
            self.test_files.append(midi_file)
            
            # Synthesize
            output_file = tempfile.mktemp(suffix='.wav')
            self.test_files.append(output_file)
            
            self.synthesizer.synthesize_midi(midi_file, output_file, use_fluidsynth=False)
            
            # Verify output
            self.assertTrue(os.path.exists(output_file))
            
            # Load and verify audio has content
            audio, sr = sf.read(output_file)
            self.assertGreater(len(audio), 0)
    
    def test_different_sample_rates(self):
        """Test synthesis with different sample rates."""
        midi_file = self.create_test_midi()
        
        for sample_rate in [22050, 44100, 48000]:
            synthesizer = MIDISynthesizer(sample_rate=sample_rate)
            
            output_file = tempfile.mktemp(suffix='.wav')
            self.test_files.append(output_file)
            
            synthesizer.synthesize_midi(midi_file, output_file, use_fluidsynth=False)
            
            # Verify sample rate
            audio, sr = sf.read(output_file)
            self.assertEqual(sr, sample_rate)
    
    def test_find_default_soundfont(self):
        """Test the default SoundFont finding functionality."""
        # This test just verifies the method runs without error
        # Since we can't guarantee SoundFont availability in test environment
        soundfont_path = self.synthesizer._find_default_soundfont()
        
        # Should return None or a valid path
        if soundfont_path is not None:
            self.assertIsInstance(soundfont_path, str)
    
    def test_multiple_notes_and_tracks(self):
        """Test synthesis with multiple notes and complex MIDI."""
        # Create complex MIDI with multiple overlapping notes
        notes = [
            (60, 0.0, 2.0),  # C4
            (64, 0.5, 2.5),  # E4
            (67, 1.0, 3.0),  # G4
            (72, 1.5, 3.5),  # C5
        ]
        
        midi_file = self.create_test_midi(notes)
        output_file = tempfile.mktemp(suffix='.wav')
        self.test_files.append(output_file)
        
        # Synthesize
        self.synthesizer.synthesize_midi(midi_file, output_file, use_fluidsynth=False)
        
        # Verify output
        self.assertTrue(os.path.exists(output_file))
        
        # Load and verify audio
        audio, sr = sf.read(output_file)
        self.assertGreater(len(audio), 0)
        
        # Audio should be longer since we have notes up to 3.5 seconds
        expected_min_length = int(3.0 * sr)
        self.assertGreater(len(audio), expected_min_length)
    
    def test_output_directory_creation(self):
        """Test that output directories are created automatically."""
        midi_file = self.create_test_midi()
        
        # Create output path in non-existent directory
        output_dir = tempfile.mkdtemp()
        os.rmdir(output_dir)  # Remove it so it doesn't exist
        
        output_file = os.path.join(output_dir, "nested", "output.wav")
        self.test_files.append(output_file)
        
        # Synthesize - should create directories
        self.synthesizer.synthesize_midi(midi_file, output_file, use_fluidsynth=False)
        
        # Verify file was created
        self.assertTrue(os.path.exists(output_file))


if __name__ == '__main__':
    unittest.main()
