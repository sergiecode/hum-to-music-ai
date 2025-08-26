"""
Test configuration and utilities for Hum-to-Music AI tests.
"""

import os
import sys
import tempfile
import numpy as np
import soundfile as sf
from pathlib import Path

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Test configuration
TEST_SAMPLE_RATE = 22050
TEST_DURATION = 2.0  # seconds
TEST_OUTPUT_DIR = tempfile.mkdtemp(prefix="hum_to_music_test_")


def create_test_audio(frequency=440, duration=2.0, sample_rate=22050, filename=None):
    """
    Create a test audio file with a sine wave at specified frequency.
    
    Args:
        frequency: Frequency in Hz (default: A4 = 440Hz)
        duration: Duration in seconds
        sample_rate: Audio sample rate
        filename: Output filename (if None, creates temp file)
        
    Returns:
        Path to created audio file
    """
    # Generate sine wave
    t = np.linspace(0, duration, int(duration * sample_rate))
    audio = 0.5 * np.sin(2 * np.pi * frequency * t)
    
    # Add some vibrato to make it more realistic
    vibrato = 0.02 * np.sin(2 * np.pi * 5 * t)  # 5Hz vibrato
    audio = audio * (1 + vibrato)
    
    # Create output file
    if filename is None:
        fd, filename = tempfile.mkstemp(suffix='.wav', dir=TEST_OUTPUT_DIR)
        os.close(fd)
    
    # Save audio file
    sf.write(filename, audio, sample_rate)
    return filename


def create_test_melody(frequencies=[440, 494, 523, 587], note_duration=0.5, filename=None):
    """
    Create a test audio file with a melody (sequence of notes).
    
    Args:
        frequencies: List of frequencies for the melody
        note_duration: Duration of each note in seconds
        filename: Output filename
        
    Returns:
        Path to created audio file
    """
    sample_rate = TEST_SAMPLE_RATE
    total_duration = len(frequencies) * note_duration
    audio = np.array([])
    
    for freq in frequencies:
        # Generate note
        t = np.linspace(0, note_duration, int(note_duration * sample_rate))
        note = 0.5 * np.sin(2 * np.pi * freq * t)
        
        # Add envelope (attack, decay, sustain, release)
        envelope = np.ones_like(t)
        attack_samples = int(0.1 * note_duration * sample_rate)
        release_samples = int(0.1 * note_duration * sample_rate)
        
        # Attack
        envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        # Release
        envelope[-release_samples:] = np.linspace(1, 0, release_samples)
        
        note = note * envelope
        audio = np.concatenate([audio, note])
    
    # Create output file
    if filename is None:
        fd, filename = tempfile.mkstemp(suffix='.wav', dir=TEST_OUTPUT_DIR)
        os.close(fd)
    
    sf.write(filename, audio, sample_rate)
    return filename


def cleanup_test_files():
    """Clean up temporary test files."""
    import shutil
    if os.path.exists(TEST_OUTPUT_DIR):
        shutil.rmtree(TEST_OUTPUT_DIR)


def get_test_data_dir():
    """Get the test data directory path."""
    return os.path.join(os.path.dirname(__file__), 'test_data')


def ensure_test_data_dir():
    """Ensure test data directory exists."""
    test_data_dir = get_test_data_dir()
    os.makedirs(test_data_dir, exist_ok=True)
    return test_data_dir
