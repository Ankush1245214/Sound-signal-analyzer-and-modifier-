"""
Digital Signal Processing (DSP) module for audio analysis.

This module provides core DSP functions for audio processing including FFT computation,
band-pass filtering, and vocal enhancement through gain application.
"""

import numpy as np
from scipy import signal
from scipy.fftpack import fft, fftfreq
from typing import Tuple, Optional
from pathlib import Path
import tempfile
import subprocess
import shutil


def compute_fft(audio_data: np.ndarray, sample_rate: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute the Fast Fourier Transform (FFT) of audio data.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        
    Returns:
        Tuple of (frequencies, magnitudes) where:
            - frequencies: Array of frequency values (Hz)
            - magnitudes: Array of magnitude values (normalized)
    """
    # Compute FFT
    fft_result = fft(audio_data)
    
    # Compute frequency array
    n = len(audio_data)
    frequencies = fftfreq(n, 1 / sample_rate)
    
    # Get magnitude spectrum (take only positive frequencies)
    magnitudes = np.abs(fft_result[:n // 2]) / n
    frequencies = frequencies[:n // 2]
    
    return frequencies, magnitudes


def band_pass_filter(
    audio_data: np.ndarray,
    sample_rate: int,
    lowcut: float = 80.0,
    highcut: float = 3000.0,
    order: int = 5
) -> np.ndarray:
    """
    Apply a band-pass filter to audio data.
    
    This filter removes frequencies outside the specified range, useful for
    isolating vocal frequencies and removing background noise.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        lowcut: Lower cutoff frequency in Hz (default: 80 Hz)
        highcut: Upper cutoff frequency in Hz (default: 3000 Hz)
        order: Filter order (default: 5)
        
    Returns:
        Filtered audio data as numpy array
    """
    # Design band-pass Butterworth filter
    nyquist = sample_rate / 2.0
    
    # Ensure cutoff frequencies are within valid range
    lowcut = max(1, min(lowcut, nyquist - 1))
    highcut = max(lowcut + 1, min(highcut, nyquist - 1))
    
    # Normalize frequencies to Nyquist frequency
    low = lowcut / nyquist
    high = highcut / nyquist
    
    # Design filter
    b, a = signal.butter(order, [low, high], btype='band')
    
    # Apply filter using filtfilt for zero-phase distortion
    filtered_audio = signal.filtfilt(b, a, audio_data)
    
    return filtered_audio


def boost_vocals(
    audio_data: np.ndarray,
    gain_db: float = 6.0
) -> np.ndarray:
    """
    Boost vocal levels by applying gain to audio data.
    
    Converts gain from dB to linear scale and applies multiplicative gain
    while preventing clipping.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        gain_db: Gain in decibels (default: 6 dB)
        
    Returns:
        Audio data with applied gain, clipped to [-1, 1] range
    """
    # Convert dB to linear gain
    linear_gain = 10 ** (gain_db / 20.0)
    
    # Apply gain
    boosted_audio = audio_data * linear_gain
    
    # Prevent clipping
    max_val = np.max(np.abs(boosted_audio))
    if max_val > 1.0:
        boosted_audio = boosted_audio / max_val
    
    return boosted_audio


def noise_reduction(
    audio_data: np.ndarray,
    sample_rate: int,
    threshold_db: float = -40.0
) -> np.ndarray:
    """
    Reduce noise using spectral gating.
    
    This function computes the spectrum and attenuates frequencies below
    a certain threshold, effectively reducing background noise.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        threshold_db: Noise threshold in dB (default: -40 dB)
        
    Returns:
        Noise-reduced audio data
    """
    # Compute FFT
    fft_result = fft(audio_data)
    n = len(audio_data)
    
    # Get magnitude spectrum
    magnitude = np.abs(fft_result)
    
    # Convert to dB
    magnitude_db = 20 * np.log10(magnitude + 1e-10)
    
    # Create noise gate mask
    noise_gate = magnitude_db > threshold_db
    
    # Apply gate to both positive and negative frequencies
    fft_result[:n // 2] = fft_result[:n // 2] * noise_gate[:n // 2]
    fft_result[n // 2:] = fft_result[n // 2:] * noise_gate[:n // 2][::-1]
    
    # Inverse FFT
    reduced_audio = np.real(np.fft.ifft(fft_result))
    
    return reduced_audio


def enhance_audio(
    audio_data: np.ndarray,
    sample_rate: int,
    apply_noise_reduction: bool = True,
    apply_filter: bool = True,
    apply_boost: bool = True
) -> np.ndarray:
    """
    Comprehensive audio enhancement pipeline.
    
    Applies noise reduction, band-pass filtering, and vocal boosting in sequence.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        apply_noise_reduction: Whether to apply noise reduction (default: True)
        apply_filter: Whether to apply band-pass filter (default: True)
        apply_boost: Whether to apply vocal boost (default: True)
        
    Returns:
        Enhanced audio data
    """
    enhanced = audio_data.copy()
    
    if apply_noise_reduction:
        enhanced = noise_reduction(enhanced, sample_rate)
    
    if apply_filter:
        enhanced = band_pass_filter(enhanced, sample_rate, lowcut=80, highcut=3000)
    
    if apply_boost:
        enhanced = boost_vocals(enhanced, gain_db=6.0)
    
    return enhanced


def get_dominant_frequency(
    audio_data: np.ndarray,
    sample_rate: int
) -> float:
    """
    Find the dominant frequency in the audio data.
    
    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        
    Returns:
        Dominant frequency in Hz
    """
    frequencies, magnitudes = compute_fft(audio_data, sample_rate)
    
    # Find the frequency with maximum magnitude
    dominant_idx = np.argmax(magnitudes)
    dominant_freq = frequencies[dominant_idx]
    
    return dominant_freq


def separate_vocals_and_instruments(
    audio_data: np.ndarray,
    sample_rate: int,
    vocal_lowcut: float = 120.0,
    vocal_highcut: float = 3500.0,
    filter_order: int = 4
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Separate an audio track into estimated vocals and instruments stems.

    This implementation uses a vocal-focused band-pass estimate and computes
    the instrumental stem as the residual (original - vocals).

    Args:
        audio_data: 1D numpy array containing audio samples
        sample_rate: Sample rate in Hz
        vocal_lowcut: Lower cutoff for vocal band estimate (Hz)
        vocal_highcut: Upper cutoff for vocal band estimate (Hz)
        filter_order: Butterworth filter order

    Returns:
        Tuple of (vocals, instruments), both clipped to [-1, 1]
    """
    # Estimate vocals from a typical vocal frequency band.
    vocals = band_pass_filter(
        audio_data=audio_data,
        sample_rate=sample_rate,
        lowcut=vocal_lowcut,
        highcut=vocal_highcut,
        order=filter_order
    )

    # Instruments are modeled as the residual from the original track.
    instruments = audio_data - vocals

    # Normalize conservatively to prevent clipping while preserving dynamics.
    max_v = np.max(np.abs(vocals)) if len(vocals) > 0 else 0.0
    max_i = np.max(np.abs(instruments)) if len(instruments) > 0 else 0.0
    if max_v > 1.0:
        vocals = vocals / max_v
    if max_i > 1.0:
        instruments = instruments / max_i

    vocals = np.clip(vocals, -1.0, 1.0)
    instruments = np.clip(instruments, -1.0, 1.0)
    return vocals, instruments


def is_demucs_available() -> bool:
    """Return True if Demucs CLI is available in current environment."""
    return shutil.which("demucs") is not None and shutil.which("ffmpeg") is not None


def separate_vocals_and_instruments_demucs(
    audio_data: np.ndarray,
    sample_rate: int,
    model_name: str = "htdemucs",
    min_duration_sec: float = 8.0
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Separate vocals/instruments using Demucs for higher-quality stems.

    Args:
        audio_data: 1D mono audio signal
        sample_rate: Sample rate
        model_name: Demucs model variant (default: htdemucs)

    Returns:
        Tuple of (vocals, instruments/no_vocals), normalized in [-1, 1]

    Raises:
        RuntimeError: If Demucs is not installed or separation fails.
    """
    if not is_demucs_available():
        raise RuntimeError(
            "Demucs is not installed. Install it with: pip install demucs"
        )

    with tempfile.TemporaryDirectory(prefix="demucs_sep_") as tmpdir:
        tmpdir_path = Path(tmpdir)
        input_wav = tmpdir_path / "input.wav"
        output_dir = tmpdir_path / "output"

        # Pad very short clips to avoid Demucs edge-case failures.
        original_len = len(audio_data)
        min_samples = int(max(1.0, min_duration_sec) * sample_rate)
        demucs_input = audio_data
        if original_len < min_samples:
            padded = np.zeros(min_samples, dtype=np.float32)
            padded[:original_len] = audio_data.astype(np.float32)
            demucs_input = padded

        # Write temp input wav for Demucs CLI.
        import soundfile as sf  # local import to avoid hard dependency in module import path
        sf.write(str(input_wav), demucs_input, sample_rate)

        model_candidates = [model_name, "mdx_extra", "mdx"]
        last_error = "unknown Demucs error"
        vocals_path = None
        instruments_path = None

        for candidate in model_candidates:
            cmd = [
                "demucs",
                "--two-stems=vocals",
                "-n",
                candidate,
                "--out",
                str(output_dir),
                str(input_wav),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0:
                raw_error = (proc.stderr or proc.stdout or "").strip()
                meaningful_lines = []
                for line in raw_error.splitlines():
                    stripped = line.strip()
                    if not stripped:
                        continue
                    if "%" in stripped and "|" in stripped and "seconds/s" in stripped:
                        continue
                    meaningful_lines.append(stripped)
                concise = meaningful_lines[0] if meaningful_lines else "unknown Demucs error"
                last_error = f"{candidate}: {concise}"
                continue

            vocals_matches = list(output_dir.rglob("vocals.wav"))
            instruments_matches = list(output_dir.rglob("no_vocals.wav"))
            if vocals_matches and instruments_matches:
                vocals_path = vocals_matches[0]
                instruments_path = instruments_matches[0]
                break

        if vocals_path is None or instruments_path is None:
            raise RuntimeError(f"Demucs separation failed: {last_error}")

        vocals, vocals_sr = sf.read(str(vocals_path))
        instruments, instruments_sr = sf.read(str(instruments_path))

        # Convert multi-channel to mono for consistency with app pipeline.
        if vocals.ndim > 1:
            vocals = np.mean(vocals, axis=1)
        if instruments.ndim > 1:
            instruments = np.mean(instruments, axis=1)

        # Keep downstream behavior consistent with app playback/export sample rate.
        if vocals_sr != sample_rate:
            vocals = signal.resample_poly(vocals, sample_rate, vocals_sr)
        if instruments_sr != sample_rate:
            instruments = signal.resample_poly(instruments, sample_rate, instruments_sr)

        # Trim back to original duration if we padded before separation.
        vocals = vocals[:original_len]
        instruments = instruments[:original_len]

        vocals = np.clip(vocals, -1.0, 1.0)
        instruments = np.clip(instruments, -1.0, 1.0)
        return vocals.astype(np.float32), instruments.astype(np.float32)
