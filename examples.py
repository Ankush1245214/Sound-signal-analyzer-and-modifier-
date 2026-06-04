"""
Example usage script for Sound Signal Analyzer.

This script demonstrates how to use the Sound Signal Analyzer library
for audio processing, analysis, and enhancement.

Usage:
    python examples.py
"""

import numpy as np
import soundfile as sf
from pathlib import Path
import time

from dsp import (
    compute_fft,
    band_pass_filter,
    boost_vocals,
    noise_reduction,
    enhance_audio,
    get_dominant_frequency
)
from database import Database


def example_1_basic_analysis():
    """Example 1: Basic audio analysis."""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Basic Audio Analysis")
    print("=" * 60)
    
    # Create a simple test signal (sine wave at 440 Hz)
    sample_rate = 44100
    duration = 2  # seconds
    frequency = 440  # Hz (musical note A4)
    
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    audio = np.sin(2 * np.pi * frequency * t)
    
    print(f"\nCreated test signal:")
    print(f"  Duration: {duration} seconds")
    print(f"  Sample rate: {sample_rate} Hz")
    print(f"  Frequency: {frequency} Hz")
    
    # Analyze
    dominant_freq = get_dominant_frequency(audio, sample_rate)
    frequencies, magnitudes = compute_fft(audio, sample_rate)
    
    print(f"\nAnalysis results:")
    print(f"  Detected dominant frequency: {dominant_freq:.2f} Hz")
    print(f"  Frequency range: {frequencies[0]:.2f} - {frequencies[-1]:.2f} Hz")
    print(f"  Max magnitude: {magnitudes.max():.4f}")


def example_2_filtering():
    """Example 2: Apply band-pass filter."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Band-Pass Filtering")
    print("=" * 60)
    
    # Create signal with multiple frequencies
    sample_rate = 44100
    duration = 2
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Mix: low freq (50 Hz) + vocal range (500 Hz) + high freq (8000 Hz)
    audio = (0.3 * np.sin(2 * np.pi * 50 * t) +
             0.5 * np.sin(2 * np.pi * 500 * t) +
             0.2 * np.sin(2 * np.pi * 8000 * t))
    
    print(f"\nCreated mixed signal with frequencies:")
    print(f"  Low: 50 Hz (noise)")
    print(f"  Mid: 500 Hz (speech)")
    print(f"  High: 8000 Hz (noise)")
    
    # Apply band-pass filter
    filtered = band_pass_filter(audio, sample_rate, lowcut=80, highcut=3000)
    
    # Analyze before and after
    orig_dom_freq = get_dominant_frequency(audio, sample_rate)
    filt_dom_freq = get_dominant_frequency(filtered, sample_rate)
    
    print(f"\nFiltering results:")
    print(f"  Original dominant frequency: {orig_dom_freq:.2f} Hz")
    print(f"  Filtered dominant frequency: {filt_dom_freq:.2f} Hz")
    print(f"  RMS before: {np.sqrt(np.mean(audio ** 2)):.4f}")
    print(f"  RMS after: {np.sqrt(np.mean(filtered ** 2)):.4f}")


def example_3_vocal_boost():
    """Example 3: Apply vocal boost."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Vocal Boost")
    print("=" * 60)
    
    sample_rate = 44100
    duration = 1
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Create signal
    audio = 0.2 * np.sin(2 * np.pi * 200 * t)
    
    print(f"\nOriginal signal:")
    print(f"  RMS level: {np.sqrt(np.mean(audio ** 2)):.4f}")
    print(f"  Peak: {np.max(np.abs(audio)):.4f}")
    
    # Boost by 6 dB
    boosted = boost_vocals(audio, gain_db=6)
    
    print(f"\nAfter +6 dB boost:")
    print(f"  RMS level: {np.sqrt(np.mean(boosted ** 2)):.4f}")
    print(f"  Peak: {np.max(np.abs(boosted)):.4f}")
    print(f"  Linear gain: {10 ** (6 / 20):.2f}x")


def example_4_noise_reduction():
    """Example 4: Apply noise reduction."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Noise Reduction")
    print("=" * 60)
    
    sample_rate = 44100
    duration = 2
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Create signal with noise
    signal = 0.5 * np.sin(2 * np.pi * 500 * t)  # Clean signal
    noise = 0.1 * np.random.randn(len(t))  # White noise
    audio = signal + noise
    
    print(f"\nSignal + noise:")
    print(f"  Signal RMS: {np.sqrt(np.mean(signal ** 2)):.4f}")
    print(f"  Noise RMS: {np.sqrt(np.mean(noise ** 2)):.4f}")
    print(f"  Mixed RMS: {np.sqrt(np.mean(audio ** 2)):.4f}")
    
    # Apply noise reduction
    reduced = noise_reduction(audio, sample_rate, threshold_db=-40)
    
    print(f"\nAfter noise reduction:")
    print(f"  RMS: {np.sqrt(np.mean(reduced ** 2)):.4f}")
    print(f"  Noise gate threshold: -40 dB")


def example_5_full_enhancement():
    """Example 5: Full enhancement pipeline."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Full Enhancement Pipeline")
    print("=" * 60)
    
    # Create realistic speech-like signal
    sample_rate = 44100
    duration = 2
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Simulate speech with multiple harmonics
    fundamental = 200  # Speaker fundamental
    speech = 0.3 * np.sin(2 * np.pi * fundamental * t)
    for harmonic in range(2, 6):
        speech += 0.2 / harmonic * np.sin(2 * np.pi * fundamental * harmonic * t)
    
    # Add noise
    noise = 0.05 * np.random.randn(len(t))
    audio = speech + noise
    
    print(f"\nOriginal signal (speech + noise):")
    print(f"  RMS: {np.sqrt(np.mean(audio ** 2)):.4f}")
    print(f"  Dominant frequency: {get_dominant_frequency(audio, sample_rate):.2f} Hz")
    
    # Apply full enhancement
    enhanced = enhance_audio(audio, sample_rate)
    
    print(f"\nAfter full enhancement:")
    print(f"  RMS: {np.sqrt(np.mean(enhanced ** 2)):.4f}")
    print(f"  Dominant frequency: {get_dominant_frequency(enhanced, sample_rate):.2f} Hz")
    print(f"\nEnhancement steps applied:")
    print(f"  1. Noise reduction (spectral gating)")
    print(f"  2. Band-pass filter (80-3000 Hz)")
    print(f"  3. Vocal boost (+6 dB)")


def example_6_database():
    """Example 6: Database operations."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Database Operations")
    print("=" * 60)
    
    try:
        # Initialize database
        db = Database('audio_examples.db')
        db.create_tables()
        
        print("\nDatabase initialized successfully")
        
        # Create test audio
        sample_rate = 44100
        duration = 1
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio = 0.5 * np.sin(2 * np.pi * 440 * t)
        
        # Insert audio file metadata
        print("\nInserting audio file metadata...")
        audio_id = db.insert_audio_file(
            filename='test_440hz.wav',
            duration=duration,
            sample_rate=sample_rate,
            file_size=88200,
            channels=1
        )
        print(f"  Inserted with ID: {audio_id}")
        
        # Insert processing results
        print("\nInserting processing results...")
        result_id = db.insert_processing_result(
            audio_id=audio_id,
            dominant_frequency=440.0,
            rms_level=np.sqrt(np.mean(audio ** 2)),
            enhanced=False,
            processing_time_ms=50.5
        )
        print(f"  Inserted with ID: {result_id}")
        
        # Retrieve data
        print("\nRetrieving data...")
        audio_file = db.get_audio_file(audio_id)
        print(f"  Audio file: {audio_file['filename']}")
        print(f"  Duration: {audio_file['duration']} seconds")
        
        results = db.get_processing_results(audio_id)
        print(f"  Processing results: {len(results)} record(s)")
        if results:
            print(f"  Dominant frequency: {results[0]['dominant_frequency']:.2f} Hz")
        
        # Statistics
        stats = db.get_statistics()
        print(f"\nDatabase statistics:")
        print(f"  Total audio files: {stats['total_audio_files']}")
        print(f"  Total processing results: {stats['total_processing_results']}")
        print(f"  Enhanced files: {stats['enhanced_files']}")
        
        db.close()
        print("\n✓ Database example completed")
        
    except Exception as e:
        print(f"\n✗ Database example error: {e}")


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("SOUND SIGNAL ANALYZER - USAGE EXAMPLES".center(60))
    print("=" * 60)
    
    try:
        example_1_basic_analysis()
        example_2_filtering()
        example_3_vocal_boost()
        example_4_noise_reduction()
        example_5_full_enhancement()
        example_6_database()
        
        print("\n" + "=" * 60)
        print("✓ ALL EXAMPLES COMPLETED SUCCESSFULLY".center(60))
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error running examples: {e}\n")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
