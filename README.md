"""
Sound Signal Analyzer - README

A comprehensive Python package for analyzing and enhancing audio files offline.
This project provides tools for audio processing including FFT analysis, filtering,
vocal enhancement, and noise reduction.

## Features

✨ **Core DSP Module**
- Fast Fourier Transform (FFT) for frequency spectrum analysis
- Band-pass filtering (80-3000 Hz default)
- Vocal boost with gain control
- Spectral noise reduction
- Comprehensive audio enhancement pipeline

🎛️ **Command-Line Interface (CLI)**
- Analyze .wav files and display metadata
- Print frequency analysis and dominant frequency
- Apply audio enhancement with customizable options
- Save enhanced audio files
- Colored console output for better visibility

🌐 **Streamlit Web Application**
- User-friendly web interface for audio processing
- Real-time waveform visualization
- Frequency spectrum analysis
- Spectrogram generation
- Side-by-side comparison of original vs. enhanced audio
- Download enhanced audio files
- Responsive design with custom styling

💾 **SQLite Database Integration**
- Store audio file metadata
- Track processing results
- Record enhancement history
- Query capabilities for analysis and reporting

## Project Structure

```
sound_project/
├── dsp.py                  # Digital Signal Processing module
├── cli.py                  # Command-line interface
├── app.py                  # Streamlit web application
├── database.py             # SQLite database management
├── requirements.txt        # Python dependencies
├── audio.db               # SQLite database (auto-created)
└── README.md              # This file
```

## Installation

1. Clone or download the project
2. Navigate to the project directory:
   ```bash
   cd sound_project
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### CLI Usage

#### Basic Analysis
```bash
python cli.py input.wav
```

Displays:
- Audio metadata (duration, sample rate, channels, file size, RMS level)
- Frequency analysis (dominant frequency, peak vocal frequency)
- Waveform information

#### Enhance Audio
```bash
python cli.py input.wav --enhance --output enhanced.wav
```

Applies:
- Noise reduction (spectral gating)
- Band-pass filter (80-3000 Hz)
- Vocal boost (+6 dB)

#### Additional Options
```bash
python cli.py --help                          # Show all options
python cli.py input.wav --no-metadata         # Skip metadata display
python cli.py voice.wav --enhance             # Auto-generate output filename
```

### Streamlit Web App

1. Start the application:
   ```bash
   streamlit run app.py
   ```

2. Open browser to `http://localhost:8501`

3. Features:
   - **Upload**: Select a .wav file
   - **Analyze**: View waveform and frequency spectrum
   - **Spectrogram**: Visualize frequency content over time
   - **Enhance**: Apply noise reduction and vocal boost
   - **Compare**: Side-by-side original vs. enhanced comparison
   - **Download**: Save enhanced audio

### Python Module Usage

```python
from dsp import compute_fft, band_pass_filter, enhance_audio
import soundfile as sf
import numpy as np

# Load audio
audio, sr = sf.read('input.wav')

# Compute FFT
frequencies, magnitudes = compute_fft(audio, sr)

# Apply band-pass filter
filtered = band_pass_filter(audio, sr, lowcut=80, highcut=3000)

# Full enhancement pipeline
enhanced = enhance_audio(audio, sr)

# Save result
sf.write('output.wav', enhanced, sr)
```

### Database Usage

```python
from database import Database

# Initialize database
db = Database('audio.db')
db.create_tables()

# Insert audio file metadata
audio_id = db.insert_audio_file(
    filename='sample.wav',
    duration=5.5,
    sample_rate=44100,
    file_size=480000
)

# Insert processing results
db.insert_processing_result(
    audio_id=audio_id,
    dominant_frequency=440.5,
    rms_level=0.25,
    enhanced=True,
    enhanced_file='sample_enhanced.wav'
)

# Retrieve results
results = db.get_all_results()
stats = db.get_statistics()

# Close connection
db.close()
```

## API Reference

### dsp.py Functions

**compute_fft(audio_data, sample_rate) → (frequencies, magnitudes)**
- Compute FFT and return frequency spectrum

**band_pass_filter(audio_data, sample_rate, lowcut=80, highcut=3000, order=5) → filtered_audio**
- Apply Butterworth band-pass filter

**boost_vocals(audio_data, gain_db=6.0) → boosted_audio**
- Apply gain to audio data with clipping prevention

**noise_reduction(audio_data, sample_rate, threshold_db=-40) → reduced_audio**
- Reduce noise using spectral gating

**enhance_audio(audio_data, sample_rate, ...) → enhanced_audio**
- Complete enhancement pipeline

**get_dominant_frequency(audio_data, sample_rate) → frequency**
- Find the dominant frequency in audio

### cli.py Functions

**main()**
- Entry point for CLI application
- Parse command-line arguments
- Load and process audio files

### app.py Functions

**load_audio_file(uploaded_file) → (audio_data, sample_rate)**
- Load audio from Streamlit file upload

**display_metadata(audio_data, sample_rate)**
- Display audio metadata in Streamlit

**plot_waveform(audio_data, sample_rate, title)**
- Plot waveform using Matplotlib

**plot_frequency_spectrum(audio_data, sample_rate, title)**
- Plot frequency spectrum

**plot_spectrogram(audio_data, sample_rate)**
- Generate and display spectrogram

### database.py Classes

**Database(db_path='audio.db')**
- SQLite database manager
- Methods: create_tables(), insert_audio_file(), insert_processing_result(),
  get_audio_file(), get_all_results(), get_enhanced_files(), get_statistics()

## Audio Enhancement Pipeline

The enhancement pipeline consists of three stages:

1. **Noise Reduction** (Spectral Gating)
   - Computes FFT of audio signal
   - Attenuates frequencies below threshold (-40 dB default)
   - Inverse FFT to time domain

2. **Band-pass Filtering**
   - Butterworth IIR filter
   - Default range: 80-3000 Hz (vocal frequencies)
   - Order: 5 (steeper rolloff)
   - Uses zero-phase filtfilt to avoid distortion

3. **Vocal Boost**
   - Linear gain application (6 dB default = 2x amplitude)
   - Automatic clipping prevention
   - Maintains audio in [-1, 1] range

## System Requirements

- Python 3.8 or higher
- 100 MB disk space for dependencies
- 4 GB RAM recommended for processing

## Dependencies

- **numpy**: Numerical computing
- **scipy**: Scientific computing (FFT, filtering)
- **matplotlib**: Visualization
- **soundfile**: Audio I/O
- **streamlit**: Web framework
- **tqdm**: Progress bars
- **colorama**: Colored terminal output

## Performance Considerations

- FFT computation: O(n log n) where n is number of samples
- Filtering: O(n) with IIR implementation
- Processing time: ~100-200ms for typical 5-second audio on standard hardware
- Memory usage: ~10 MB for typical audio file

## Troubleshooting

**Import errors after installation**
```bash
pip install -r requirements.txt --upgrade
```

**Streamlit app won't start**
```bash
streamlit run app.py --logger.level=debug
```

**Audio file not loading**
- Ensure file is valid WAV format
- Check file permissions
- Try converting with: `ffmpeg -i input.mp3 -acodec pcm_s16le -ar 44100 output.wav`

## License

MIT License - Feel free to use, modify, and distribute.

## Contributing

Contributions welcome! Please submit pull requests or report issues.

## Author

Sound Signal Analyzer Project Team

## Support

For issues or questions:
1. Check the README
2. Review code comments
3. Test with provided examples
4. Check database.py example usage section

---

**Last Updated**: May 2026
**Version**: 1.0.0
"""
