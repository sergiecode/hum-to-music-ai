"""
Tests for config.py module.
Tests configuration functionality.
"""

import unittest
import os
from config import get_config, find_soundfont, INSTRUMENT_PRESETS, QUALITY_PRESETS


class TestConfig(unittest.TestCase):
    """Test cases for configuration functionality."""
    
    def test_get_config_default(self):
        """Test getting default configuration."""
        config = get_config()
        
        # Should contain all required sections
        required_sections = ["audio", "crepe", "midi", "synthesis", "paths", "instruments"]
        for section in required_sections:
            self.assertIn(section, config)
        
        # Check default values
        self.assertEqual(config["audio"]["sample_rate"], 22050)
        self.assertEqual(config["crepe"]["model_capacity"], "medium")
        self.assertEqual(config["midi"]["default_velocity"], 80)
    
    def test_get_config_presets(self):
        """Test configuration presets."""
        for preset in ["fast", "balanced", "high_quality"]:
            config = get_config(preset)
            
            # Should contain all sections
            self.assertIn("audio", config)
            self.assertIn("crepe", config)
            
            # Check that preset values are applied
            preset_config = QUALITY_PRESETS[preset]
            self.assertEqual(config["crepe"]["model_capacity"], preset_config["crepe_model"])
            self.assertEqual(config["audio"]["sample_rate"], preset_config["sample_rate"])
            self.assertEqual(config["audio"]["confidence_threshold"], preset_config["confidence_threshold"])
    
    def test_get_config_invalid_preset(self):
        """Test configuration with invalid preset."""
        config = get_config("invalid_preset")
        
        # Should still return valid config (ignores invalid preset)
        self.assertIn("audio", config)
        
        # Should use default values since preset doesn't exist
        self.assertEqual(config["audio"]["sample_rate"], 22050)
    
    def test_instrument_presets(self):
        """Test instrument presets."""
        # Should contain expected instruments
        expected_instruments = [
            "piano", "guitar_nylon", "guitar_steel", "violin", "viola", "cello",
            "trumpet", "trombone", "flute", "recorder", "organ", "harmonica",
            "saxophone", "clarinet"
        ]
        
        for instrument in expected_instruments:
            self.assertIn(instrument, INSTRUMENT_PRESETS)
            self.assertIsInstance(INSTRUMENT_PRESETS[instrument], int)
            self.assertGreaterEqual(INSTRUMENT_PRESETS[instrument], 0)
            self.assertLessEqual(INSTRUMENT_PRESETS[instrument], 127)
    
    def test_quality_presets(self):
        """Test quality presets structure."""
        required_presets = ["fast", "balanced", "high_quality"]
        
        for preset in required_presets:
            self.assertIn(preset, QUALITY_PRESETS)
            
            preset_config = QUALITY_PRESETS[preset]
            self.assertIn("crepe_model", preset_config)
            self.assertIn("sample_rate", preset_config)
            self.assertIn("confidence_threshold", preset_config)
            
            # Validate values
            self.assertIn(preset_config["crepe_model"], 
                         ["tiny", "small", "medium", "large", "full"])
            self.assertGreater(preset_config["sample_rate"], 0)
            self.assertGreaterEqual(preset_config["confidence_threshold"], 0.0)
            self.assertLessEqual(preset_config["confidence_threshold"], 1.0)
    
    def test_find_soundfont(self):
        """Test SoundFont finding functionality."""
        # This test just verifies the function runs without error
        # Since we can't guarantee SoundFont availability
        soundfont_path = find_soundfont()
        
        # Should return None or a valid string path
        if soundfont_path is not None:
            self.assertIsInstance(soundfont_path, str)
            # If a path is returned, the file should exist
            self.assertTrue(os.path.exists(soundfont_path))
    
    def test_config_immutability(self):
        """Test that getting config multiple times returns independent copies."""
        config1 = get_config()
        config2 = get_config()
        
        # Modify one config
        config1["audio"]["sample_rate"] = 99999
        
        # Other config should be unchanged
        self.assertNotEqual(config1["audio"]["sample_rate"], config2["audio"]["sample_rate"])
        self.assertEqual(config2["audio"]["sample_rate"], 22050)
    
    def test_paths_configuration(self):
        """Test paths configuration."""
        config = get_config()
        paths = config["paths"]
        
        # Should contain expected path keys
        expected_paths = ["data_dir", "output_dir", "soundfont_dir"]
        for path_key in expected_paths:
            self.assertIn(path_key, paths)
            self.assertIsInstance(paths[path_key], str)
    
    def test_audio_config_values(self):
        """Test audio configuration values are reasonable."""
        config = get_config()
        audio_config = config["audio"]
        
        # Sample rates should be positive
        self.assertGreater(audio_config["sample_rate"], 0)
        self.assertGreater(audio_config["synthesis_sample_rate"], 0)
        self.assertGreater(audio_config["hop_length"], 0)
        
        # Confidence threshold should be between 0 and 1
        self.assertGreaterEqual(audio_config["confidence_threshold"], 0.0)
        self.assertLessEqual(audio_config["confidence_threshold"], 1.0)
    
    def test_midi_config_values(self):
        """Test MIDI configuration values are valid."""
        config = get_config()
        midi_config = config["midi"]
        
        # Velocity should be 0-127
        self.assertGreaterEqual(midi_config["default_velocity"], 0)
        self.assertLessEqual(midi_config["default_velocity"], 127)
        
        # Instrument should be 0-127
        self.assertGreaterEqual(midi_config["default_instrument"], 0)
        self.assertLessEqual(midi_config["default_instrument"], 127)
        
        # Duration should be positive
        self.assertGreater(midi_config["note_duration_min"], 0)


if __name__ == '__main__':
    unittest.main()
