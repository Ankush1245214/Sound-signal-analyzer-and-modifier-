"""
Command-Line Interface (CLI) for Sound Signal Analyzer.

USAGE EXAMPLES:
    # Analyze a .wav file
    python cli.py input.wav

    # Analyze with metadata display
    python cli.py input.wav

    # Enhance audio (noise reduction + vocal boost) and save
    python cli.py input.wav --enhance --output enhanced.wav

    # Only apply noise reduction
    python cli.py input.wav --enhance --output denoised.wav

    # Print help
    python cli.py --help
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

import soundfile as sf
import numpy as np
from colorama import Fore, Style, init

from dsp import (
    compute_fft,
    get_dominant_frequency,
    enhance_audio,
    band_pass_filter,
    boost_vocals
)

# Initialize colorama for cross-platform colored output
init(autoreset=True)


def print_header(text: str) -> None:
    """Print a formatted header."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 60}")
    print(f"{text.center(60)}")
    print(f"{'=' * 60}{Style.RESET_ALL}\n")


def print_metadata(audio_data: np.ndarray, sample_rate: int, file_path: str) -> None:
    """
    Print audio file metadata.
    
    Args:
        audio_data: Audio samples
        sample_rate: Sample rate in Hz
        file_path: Path to the audio file
    """
    file_size = Path(file_path).stat().st_size / (1024 * 1024)  # MB
    duration = len(audio_data) / sample_rate  # seconds
    rms = np.sqrt(np.mean(audio_data ** 2))
    
    print(f"{Fore.GREEN}Audio Metadata:{Style.RESET_ALL}")
    print(f"  File: {file_path}")
    print(f"  Duration: {duration:.2f} seconds")
    print(f"  Sample Rate: {sample_rate} Hz")
    print(f"  Number of Samples: {len(audio_data):,}")
    print(f"  Channels: 1 (Mono)" if len(audio_data.shape) == 1 else f"  Channels: {audio_data.shape[1]}")
    print(f"  File Size: {file_size:.2f} MB")
    print(f"  RMS Level: {rms:.4f}")


def print_analysis(audio_data: np.ndarray, sample_rate: int) -> None:
    """
    Print frequency domain analysis.
    
    Args:
        audio_data: Audio samples
        sample_rate: Sample rate in Hz
    """
    print(f"\n{Fore.GREEN}Frequency Analysis:{Style.RESET_ALL}")
    
    # Get dominant frequency
    dominant_freq = get_dominant_frequency(audio_data, sample_rate)
    print(f"  Dominant Frequency: {dominant_freq:.2f} Hz")
    
    # Get FFT
    frequencies, magnitudes = compute_fft(audio_data, sample_rate)
    
    # Find peaks in different frequency bands
    vocal_band = (frequencies >= 80) & (frequencies <= 3000)
    if np.any(vocal_band):
        max_vocal_freq = frequencies[vocal_band][np.argmax(magnitudes[vocal_band])]
        print(f"  Peak Vocal Frequency (80-3000 Hz): {max_vocal_freq:.2f} Hz")
    
    print(f"  Frequency Range: {frequencies[0]:.2f} Hz to {frequencies[-1]:.2f} Hz")


def enhance_and_save(
    audio_data: np.ndarray,
    sample_rate: int,
    output_path: str
) -> None:
    """
    Enhance audio and save to file.
    
    Args:
        audio_data: Audio samples
        sample_rate: Sample rate in Hz
        output_path: Path to save enhanced audio
    """
    print(f"\n{Fore.YELLOW}Enhancing audio...{Style.RESET_ALL}")
    
    # Apply enhancement pipeline
    enhanced = enhance_audio(
        audio_data,
        sample_rate,
        apply_noise_reduction=True,
        apply_filter=True,
        apply_boost=True
    )
    
    # Save enhanced audio
    sf.write(output_path, enhanced, sample_rate)
    
    print(f"{Fore.GREEN}✓ Enhanced audio saved to: {output_path}{Style.RESET_ALL}")
    
    # Print analysis of enhanced audio
    print_analysis(enhanced, sample_rate)


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Sound Signal Analyzer - Process and enhance audio files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py input.wav
  python cli.py input.wav --enhance --output enhanced.wav
  python cli.py voice.wav --enhance
        """
    )
    
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to input .wav file"
    )
    
    parser.add_argument(
        "--enhance",
        action="store_true",
        help="Apply audio enhancement (noise reduction + vocal boost)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path for enhanced audio (requires --enhance)"
    )
    
    parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Skip printing audio metadata"
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not Path(args.input_file).exists():
        print(f"{Fore.RED}Error: Input file '{args.input_file}' not found{Style.RESET_ALL}")
        sys.exit(1)
    
    try:
        # Load audio file
        print_header("Sound Signal Analyzer")
        print(f"{Fore.CYAN}Loading audio file...{Style.RESET_ALL}")
        
        audio_data, sample_rate = sf.read(args.input_file)
        
        # Handle stereo audio by converting to mono
        if len(audio_data.shape) > 1:
            print(f"{Fore.YELLOW}Converting stereo to mono...{Style.RESET_ALL}")
            audio_data = np.mean(audio_data, axis=1)
        
        # Print metadata
        if not args.no_metadata:
            print_metadata(audio_data, sample_rate, args.input_file)
        
        # Print analysis
        print_analysis(audio_data, sample_rate)
        
        # Apply enhancement if requested
        if args.enhance:
            if args.output:
                enhance_and_save(audio_data, sample_rate, args.output)
            else:
                # Generate output filename
                input_path = Path(args.input_file)
                output_path = input_path.parent / f"{input_path.stem}_enhanced.wav"
                enhance_and_save(audio_data, sample_rate, str(output_path))
        
        print(f"\n{Fore.GREEN}{Style.BRIGHT}Analysis complete!{Style.RESET_ALL}\n")
        
    except Exception as e:
        print(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()
