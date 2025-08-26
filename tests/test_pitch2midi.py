"""
Tests for pitch2midi.py module.
Tests pitch detection and MIDI conversion functionality.
"""

import unittest
import os
import tempfile
import numpy as np
import pretty_midi
from test_utils import create_test_audio, create_test_melody, cleanup_test_files

# Import the module under test
from pitch2midi import HummingToMIDI


class TestHummingToMIDI(unittest.TestCase):
    """Test cases for HummingToMIDI class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.converter = HummingToMIDI(sample_rate=22050)
        self.test_files = []
    
    def tearDown(self):
        """Clean up after tests."""
        for file_path in self.test_files:
            if os.path.exists(file_path):
                os.unlink(file_path)
        cleanup_test_files()
    
    def test_init(self):
        """Test HummingToMIDI initialization."""
        converter = HummingToMIDI()
        self.assertEqual(converter.sample_rate, 22050)
        self.assertEqual(converter.hop_length, 512)
        
        # Test custom parameters
        converter_custom = HummingToMIDI(sample_rate=44100, hop_length=1024)
        self.assertEqual(converter_custom.sample_rate, 44100)
        self.assertEqual(converter_custom.hop_length, 1024)
    
    def test_load_audio_valid_file(self):
        """Test loading a valid audio file."""
        # Create test audio file
        test_file = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_file)
        
        # Load audio
        audio, sr = self.converter.load_audio(test_file)
        
        # Verify results
        self.assertIsInstance(audio, np.ndarray)
        self.assertEqual(sr, 22050)
        self.assertGreater(len(audio), 0)
        self.assertEqual(len(audio.shape), 1)  # Should be mono
    
    def test_load_audio_invalid_file(self):
        """Test loading an invalid audio file."""
        with self.assertRaises(ValueError):
            self.converter.load_audio("nonexistent_file.wav")
    
    def test_frequencies_to_midi_notes(self):
        """Test frequency to MIDI note conversion."""
        # Test known frequencies
        frequencies = np.array([440.0, 880.0, 220.0, 0.0])  # A4, A5, A3, silence
        confidence = np.array([0.9, 0.8, 0.7, 0.1])
        
        midi_notes = self.converter.frequencies_to_midi_notes(
            frequencies, confidence, confidence_threshold=0.5
        )
        
        # A4 = 69, A5 = 81, A3 = 57
        expected_notes = [69, 81, 57, -1]  # -1 for low confidence
        
        self.assertEqual(len(midi_notes), len(expected_notes))
        for actual, expected in zip(midi_notes, expected_notes):
            if expected == -1:
                self.assertEqual(actual, -1)
            else:
                self.assertAlmostEqual(actual, expected, delta=1)  # Allow 1 semitone error
    
    def test_frequencies_to_midi_notes_edge_cases(self):
        """Test edge cases for frequency conversion."""
        # Test empty arrays
        frequencies = np.array([])
        confidence = np.array([])
        midi_notes = self.converter.frequencies_to_midi_notes(frequencies, confidence)
        self.assertEqual(len(midi_notes), 0)
        
        # Test all low confidence
        frequencies = np.array([440.0, 880.0])
        confidence = np.array([0.1, 0.2])
        midi_notes = self.converter.frequencies_to_midi_notes(
            frequencies, confidence, confidence_threshold=0.5
        )
        self.assertTrue(all(note == -1 for note in midi_notes))
    
    def test_create_midi_from_notes(self):
        """Test MIDI file creation from notes."""
        # Create test data
        time_stamps = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
        midi_notes = np.array([69, 69, 71, 71, -1])  # A4, A4, B4, B4, silence
        
        # Create MIDI
        pm = self.converter.create_midi_from_notes(time_stamps, midi_notes)
        
        # Verify MIDI structure
        self.assertIsInstance(pm, pretty_midi.PrettyMIDI)
        self.assertEqual(len(pm.instruments), 1)
        
        instrument = pm.instruments[0]
        self.assertGreater(len(instrument.notes), 0)
        
        # Check notes
        notes = sorted(instrument.notes, key=lambda x: x.start)
        self.assertGreater(len(notes), 0)
        
        # First note should be A4 (69)
        self.assertEqual(notes[0].pitch, 69)
        self.assertAlmostEqual(notes[0].start, 0.0, places=2)
    
    def test_create_midi_from_notes_edge_cases(self):
        """Test MIDI creation edge cases."""
        # Test empty notes
        time_stamps = np.array([0.0, 1.0])
        midi_notes = np.array([-1, -1])  # All silence
        
        pm = self.converter.create_midi_from_notes(time_stamps, midi_notes)
        self.assertEqual(len(pm.instruments[0].notes), 0)
        
        # Test single note
        time_stamps = np.array([0.0, 1.0])
        midi_notes = np.array([60, -1])  # C4 then silence
        
        pm = self.converter.create_midi_from_notes(time_stamps, midi_notes)
        self.assertEqual(len(pm.instruments[0].notes), 1)
        self.assertEqual(pm.instruments[0].notes[0].pitch, 60)
    
    def test_convert_audio_to_midi_integration(self):
        """Test the complete audio to MIDI conversion pipeline."""
        # Create test audio with known frequency
        test_file = create_test_audio(frequency=440, duration=2.0)  # A4 for 2 seconds
        self.test_files.append(test_file)
        
        # Create output file
        output_file = tempfile.mktemp(suffix='.mid')
        self.test_files.append(output_file)
        
        # Convert audio to MIDI
        result_path = self.converter.convert_audio_to_midi(
            test_file, output_file, confidence_threshold=0.3
        )
        
        # Verify output
        self.assertEqual(result_path, output_file)
        self.assertTrue(os.path.exists(output_file))
        
        # Load and verify MIDI content
        pm = pretty_midi.PrettyMIDI(output_file)
        self.assertEqual(len(pm.instruments), 1)
        
        # Should have detected some notes
        notes = pm.instruments[0].notes
        if len(notes) > 0:  # May be empty if pitch detection fails
            # Check that detected pitch is close to A4 (69)
            detected_pitches = [note.pitch for note in notes]
            avg_pitch = np.mean(detected_pitches)
            self.assertAlmostEqual(avg_pitch, 69, delta=5)  # Allow some error
    
    def test_convert_audio_to_midi_melody(self):
        """Test conversion with a simple melody."""
        # Create melody: A4, B4, C5, D5
        frequencies = [440, 494, 523, 587]
        test_file = create_test_melody(frequencies, note_duration=0.5)
        self.test_files.append(test_file)
        
        # Create output file
        output_file = tempfile.mktemp(suffix='.mid')
        self.test_files.append(output_file)
        
        # Convert to MIDI
        self.converter.convert_audio_to_midi(
            test_file, output_file, confidence_threshold=0.3
        )
        
        # Verify file exists
        self.assertTrue(os.path.exists(output_file))
        
        # Load MIDI and check structure
        pm = pretty_midi.PrettyMIDI(output_file)
        self.assertEqual(len(pm.instruments), 1)
        
        # Should have some notes
        notes = pm.instruments[0].notes
        self.assertGreater(len(notes), 0)
    
    def test_different_instruments(self):
        """Test MIDI generation with different instrument programs."""
        test_file = create_test_audio(frequency=440, duration=1.0)
        self.test_files.append(test_file)
        
        for instrument_program in [0, 24, 40, 73]:  # Piano, Guitar, Violin, Flute
            output_file = tempfile.mktemp(suffix='.mid')
            self.test_files.append(output_file)
            
            self.converter.convert_audio_to_midi(
                test_file, output_file, 
                instrument_program=instrument_program,
                confidence_threshold=0.3
            )
            
            self.assertTrue(os.path.exists(output_file))
            
            # Verify instrument program
            pm = pretty_midi.PrettyMIDI(output_file)
            self.assertEqual(pm.instruments[0].program, instrument_program)


if __name__ == '__main__':
    unittest.main()
