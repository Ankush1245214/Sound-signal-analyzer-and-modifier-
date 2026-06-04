"""
Streamlit Web Application for Sound Signal Analyzer.

USAGE INSTRUCTIONS:
    1. Install dependencies: pip install -r requirements.txt
    2. Run the app: streamlit run app.py
    3. The app will open in your web browser at http://localhost:8501
    
FEATURES:
    - Upload .wav files
    - View audio metadata (duration, sample rate, channels)
    - Analyze audio: display waveform and frequency spectrum
    - Enhance audio: apply noise reduction and vocal boost
    - Download enhanced audio files
    - Optional spectrogram visualization
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf
from io import BytesIO
import tempfile
from pathlib import Path

from dsp import (
    compute_fft,
    get_dominant_frequency,
    band_pass_filter,
    boost_vocals,
    noise_reduction,
    separate_vocals_and_instruments,
    separate_vocals_and_instruments_demucs,
    is_demucs_available,
)


def downsample_for_plot(audio_data: np.ndarray, sample_rate: int, max_points: int = 20000) -> tuple:
    """
    Downsample audio for plotting to avoid renderer limits on large files.
    
    Returns:
        Tuple of (downsampled_audio, effective_sample_rate)
    """
    if len(audio_data) <= max_points:
        return audio_data, sample_rate

    step = int(np.ceil(len(audio_data) / max_points))
    downsampled = audio_data[::step]
    effective_sr = max(1, sample_rate // step)
    return downsampled, effective_sr


# Page configuration
st.set_page_config(
    page_title="Sound Signal Analyzer",
    page_icon="SA",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .stApp {
        background: radial-gradient(circle at top right, #141428 0%, #07070f 45%, #000000 100%);
        color: #e8f7ff;
    }
    [data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b0b15 0%, #07070f 100%);
        border-right: 1px solid rgba(0, 255, 255, 0.28);
    }
    .main-header {
        color: #76f2ff;
        font-size: 2.6em;
        font-weight: 700;
        text-align: center;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 12px;
        text-shadow: 0 0 8px rgba(118, 242, 255, 0.45), 0 0 18px rgba(255, 0, 255, 0.22);
    }
    .section-header {
        color: #ff73f4;
        font-size: 1.35em;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-top: 30px;
        margin-bottom: 12px;
    }
    [data-testid="stMetric"] {
        background: rgba(8, 12, 24, 0.88);
        border: 1px solid rgba(0, 255, 255, 0.24);
        border-radius: 10px;
        padding: 10px 12px;
        box-shadow: inset 0 0 0 1px rgba(125, 191, 255, 0.05);
    }
    .stButton > button, .stDownloadButton > button {
        border: 1px solid rgba(0, 255, 255, 0.55);
        background: linear-gradient(180deg, #151531 0%, #0d0d1f 100%);
        color: #d8f9ff;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.22s ease;
        box-shadow: 0 0 0 rgba(0, 255, 255, 0), 0 0 0 rgba(255, 0, 255, 0);
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: rgba(255, 0, 255, 0.9);
        color: #ffffff;
        transform: translateY(-1px);
        box-shadow: 0 0 12px rgba(0, 255, 255, 0.35), 0 0 18px rgba(255, 0, 255, 0.2);
    }
    .stButton > button:active, .stDownloadButton > button:active {
        transform: translateY(0);
    }
    [data-baseweb="tab-list"] {
        gap: 8px;
    }
    [data-baseweb="tab"] {
        border-radius: 8px;
        background: rgba(12, 12, 24, 0.8);
        border: 1px solid rgba(0, 255, 255, 0.2);
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: rgba(30, 8, 40, 0.8);
        border: 1px solid rgba(255, 0, 255, 0.55);
    }
    </style>
""", unsafe_allow_html=True)


def style_neon_axes(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    """Apply neon sci-fi styling to matplotlib axes."""
    ax.set_facecolor("#05070d")
    ax.set_title(title, color="#76f2ff")
    ax.set_xlabel(xlabel, color="#ff73f4")
    ax.set_ylabel(ylabel, color="#ff73f4")
    ax.tick_params(colors="#b8c7ff")
    ax.grid(True, color="#2f3a5a", alpha=0.35, linestyle="--", linewidth=0.6)
    for spine in ax.spines.values():
        spine.set_color("#3e4d7a")


def load_audio_file(uploaded_file) -> tuple:
    """
    Load audio file from Streamlit upload.
    
    Args:
        uploaded_file: File uploaded via Streamlit
        
    Returns:
        Tuple of (audio_data, sample_rate)
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        tmp.write(uploaded_file.getbuffer())
        tmp_path = tmp.name
    
    audio_data, sample_rate = sf.read(tmp_path)
    
    # Convert stereo to mono if needed
    if len(audio_data.shape) > 1:
        audio_data = np.mean(audio_data, axis=1)
    
    Path(tmp_path).unlink()
    return audio_data, sample_rate


def display_metadata(audio_data: np.ndarray, sample_rate: int) -> None:
    """Display audio metadata in Streamlit."""
    col1, col2, col3, col4 = st.columns(4)
    
    duration = len(audio_data) / sample_rate
    rms = np.sqrt(np.mean(audio_data ** 2))
    
    with col1:
        st.metric("Duration", f"{duration:.2f}s")
    
    with col2:
        st.metric("Sample Rate", f"{sample_rate} Hz")
    
    with col3:
        st.metric("Samples", f"{len(audio_data):,}")
    
    with col4:
        st.metric("RMS Level", f"{rms:.4f}")


def plot_waveform(audio_data: np.ndarray, sample_rate: int, title: str = "Waveform") -> None:
    """Plot audio waveform using Matplotlib."""
    audio_data, sample_rate = downsample_for_plot(audio_data, sample_rate, max_points=10000)
    duration = len(audio_data) / sample_rate
    time_axis = np.linspace(0, duration, len(audio_data))
    
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(time_axis, audio_data, linewidth=0.7, color="#76f2ff", antialiased=False)
    style_neon_axes(ax, title, "Time (seconds)", "Amplitude")
    
    st.pyplot(fig)
    plt.close(fig)


def plot_waveform_comparison(
    original_audio: np.ndarray,
    enhanced_audio: np.ndarray,
    sample_rate: int,
    title: str = "Original vs Enhanced Waveform"
) -> None:
    """Plot original and enhanced waveforms together with difference shading."""
    max_points = 10000
    max_len = max(len(original_audio), len(enhanced_audio))
    step = max(1, int(np.ceil(max_len / max_points)))
    effective_sample_rate = max(1, sample_rate // step)

    original_audio = original_audio[::step]
    enhanced_audio = enhanced_audio[::step]
    min_len = min(len(original_audio), len(enhanced_audio))
    original_audio = original_audio[:min_len]
    enhanced_audio = enhanced_audio[:min_len]

    duration = len(original_audio) / effective_sample_rate
    time_axis = np.linspace(0, duration, len(original_audio))
    
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(time_axis, original_audio, linewidth=0.9, color="#76f2ff", label='Original', antialiased=False)
    ax.plot(time_axis, enhanced_audio, linewidth=0.9, color="#ff73f4", label='Enhanced', antialiased=False)
    difference = np.abs(enhanced_audio - original_audio)
    ax.fill_between(
        time_axis,
        0,
        difference,
        color="#b15cff",
        alpha=0.17,
        label='|Difference|',
        interpolate=True,
        step='mid'
    )
    style_neon_axes(ax, title, "Time (seconds)", "Amplitude")
    legend = ax.legend(loc='upper right')
    legend.get_frame().set_alpha(0.2)
    legend.get_frame().set_edgecolor("#76f2ff")
    
    st.pyplot(fig)
    plt.close(fig)


def plot_frequency_spectrum(
    audio_data: np.ndarray,
    sample_rate: int,
    title: str = "Frequency Spectrum"
) -> None:
    """Plot frequency spectrum using Matplotlib."""
    audio_data, sample_rate = downsample_for_plot(audio_data, sample_rate)
    frequencies, magnitudes = compute_fft(audio_data, sample_rate)
    
    # Limit to relevant frequency range (0-8000 Hz)
    freq_limit = 8000
    mask = frequencies <= freq_limit
    
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(frequencies[mask], magnitudes[mask], linewidth=1.0, color="#ff73f4")
    style_neon_axes(ax, title, "Frequency (Hz)", "Magnitude")
    
    st.pyplot(fig)
    plt.close(fig)


def plot_spectrogram(audio_data: np.ndarray, sample_rate: int) -> None:
    """Plot spectrogram using Matplotlib."""
    audio_data, sample_rate = downsample_for_plot(audio_data, sample_rate)
    fig, ax = plt.subplots(figsize=(12, 6))
    
    _, _, _, im = ax.specgram(
        audio_data,
        Fs=sample_rate,
        cmap='cool',
        scale='dB'
    )
    style_neon_axes(ax, "Spectrogram", "Time (seconds)", "Frequency (Hz)")
    plt.colorbar(im, ax=ax, label='Power (dB)')
    
    st.pyplot(fig)
    plt.close(fig)


def save_audio_to_buffer(audio_data: np.ndarray, sample_rate: int) -> bytes:
    """Save audio to BytesIO buffer for download."""
    buffer = BytesIO()
    sf.write(buffer, audio_data, sample_rate, format='WAV')
    buffer.seek(0)
    return buffer.getvalue()


def main():
    """Main Streamlit app."""
    plt.style.use("dark_background")
    # Header
    st.markdown('<div class="main-header">Sound Signal Analyzer</div>', unsafe_allow_html=True)
    st.write("---")
    
    # Sidebar
    st.sidebar.title("Upload Audio")
    uploaded_file = st.sidebar.file_uploader(
        "Choose a .wav file",
        type=['wav'],
        help="Upload an audio file in WAV format"
    )
    
    if uploaded_file is None:
        st.info("Please upload a .wav file to begin analysis.")
        return

    st.sidebar.markdown("---")
    st.sidebar.subheader("Control Panel")
    apply_noise_reduction = st.sidebar.checkbox("Noise Reduction", value=True)
    apply_filter = st.sidebar.checkbox("Band-pass Filter", value=True)
    apply_boost = st.sidebar.checkbox("Vocal Boost", value=True)
    if apply_filter:
        lowcut = st.sidebar.slider("Low Cutoff (Hz)", 20, 500, 80, step=10)
        highcut = st.sidebar.slider("High Cutoff (Hz)", 1000, 10000, 3000, step=100)
    else:
        lowcut, highcut = 80, 3000
    if apply_noise_reduction:
        noise_threshold_db = st.sidebar.slider("Noise Gate Threshold (dB)", -80.0, -20.0, -40.0, step=1.0)
    else:
        noise_threshold_db = -40.0
    if apply_boost:
        gain_db = st.sidebar.slider("Boost Factor (dB)", 0.0, 12.0, 6.0, step=0.5)
    else:
        gain_db = 0.0

    st.sidebar.markdown("---")
    st.sidebar.subheader("Separation Engine")
    separation_engine = st.sidebar.radio(
        "Quality",
        options=["Studio (AI Demucs)", "Fast (DSP)"],
        index=0
    )
    demucs_ready = is_demucs_available()
    if separation_engine == "Studio (AI Demucs)" and not demucs_ready:
        st.sidebar.warning("Studio mode needs Demucs + FFmpeg. Using Fast (DSP) fallback.")
    
    # Load audio
    try:
        audio_data, sample_rate = load_audio_file(uploaded_file)
    except Exception as e:
        st.error(f"Error loading audio file: {str(e)}")
        return

    # Clear previous enhanced audio when a new file is uploaded
    if st.session_state.get("preview_filename") != uploaded_file.name:
        st.session_state.preview_filename = uploaded_file.name
        st.session_state.enhanced_audio = None
        st.session_state.enhanced_buffer = None
        st.session_state.vocals_buffer = None
        st.session_state.instruments_buffer = None
        st.session_state.preview_mode = "Original"

    # Display metadata
    st.markdown('<div class="section-header">Audio Metadata</div>', unsafe_allow_html=True)
    display_metadata(audio_data, sample_rate)
    
    # Audio preview
    original_buffer = save_audio_to_buffer(audio_data, sample_rate)
    preview_mode = st.radio(
        "Preview Mode",
        ("Original", "Enhanced"),
        index=0 if st.session_state.get("enhanced_buffer") is None else 1,
        horizontal=True
    )
    
    if preview_mode == "Enhanced" and st.session_state.get("enhanced_buffer") is None:
        st.warning("Enhance the audio first to preview the enhanced version.")
        st.audio(original_buffer, format='audio/wav')
    else:
        preview_buffer = st.session_state.get("enhanced_buffer") if preview_mode == "Enhanced" else original_buffer
        st.markdown(f"**{preview_mode} Audio Preview:**")
        st.audio(preview_buffer, format='audio/wav')
    
    # Dominant frequency
    dominant_freq = get_dominant_frequency(audio_data, sample_rate)
    st.write(f"**Dominant Frequency:** {dominant_freq:.2f} Hz")
    
    st.write("---")
    
    # Analysis section
    st.markdown('<div class="section-header">Audio Analysis</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Analyze Audio", use_container_width=True, key="analyze_btn"):
            st.info("Generating analysis plots...")
            
            with st.spinner("Computing FFT..."):
                plot_waveform(audio_data, sample_rate, "Original Waveform")
            
            with st.spinner("Computing frequency spectrum..."):
                plot_frequency_spectrum(audio_data, sample_rate, "Frequency Spectrum")
    
    with col2:
        if st.button("Show Spectrogram", use_container_width=True, key="spectrogram_btn"):
            st.info("Generating spectrogram...")
            with st.spinner("Computing spectrogram..."):
                plot_spectrogram(audio_data, sample_rate)
    
    st.write("---")
    
    # Enhancement section
    st.markdown('<div class="section-header">Audio Enhancement</div>', unsafe_allow_html=True)
    st.caption(
        f"Active controls -> Noise Reduction: {'On' if apply_noise_reduction else 'Off'} | "
        f"Filter: {lowcut}-{highcut} Hz | Boost: {gain_db:.1f} dB"
    )
    
    # Enhance button
    if st.button("Enhance Audio", use_container_width=True, key="enhance_btn"):
        try:
            with st.spinner("Enhancing audio..."):
                enhanced = audio_data.copy()
                
                if apply_noise_reduction:
                    enhanced = noise_reduction(enhanced, sample_rate, threshold_db=noise_threshold_db)
                if apply_filter:
                    enhanced = band_pass_filter(enhanced, sample_rate, lowcut, highcut)
                if apply_boost:
                    enhanced = boost_vocals(enhanced, gain_db)
                
                enhanced_buffer = save_audio_to_buffer(enhanced, sample_rate)
                st.session_state.enhanced_audio = enhanced
                st.session_state.enhanced_buffer = enhanced_buffer
                st.session_state.preview_mode = "Enhanced"
                
                # Display results
                st.success("Audio enhanced successfully.")
                
                # Create tabs for results
                tab1, tab2, tab3 = st.tabs(["Original vs Enhanced", "Frequency Comparison", "Download"])
                
                with tab1:
                    st.subheader("Overlayed Waveform Comparison")
                    plot_waveform_comparison(audio_data, enhanced, sample_rate, "Original vs Enhanced Waveform")
                
                with tab2:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Original Spectrum")
                        plot_frequency_spectrum(audio_data, sample_rate, "Original")
                    
                    with col2:
                        st.subheader("Enhanced Spectrum")
                        plot_frequency_spectrum(enhanced, sample_rate, "Enhanced")
                
                with tab3:
                    st.subheader("Download Enhanced Audio")
                    
                    # Original audio preview and download
                    st.markdown("**Original Audio Preview**")
                    st.audio(original_buffer, format='audio/wav')
                    st.download_button(
                        label="Download Original",
                        data=original_buffer,
                        file_name=f"{uploaded_file.name.replace('.wav', '')}_original.wav",
                        mime="audio/wav"
                    )
                    
                    # Enhanced audio preview and download
                    st.markdown("**Enhanced Audio Preview**")
                    st.audio(enhanced_buffer, format='audio/wav')
                    st.download_button(
                        label="Download Enhanced",
                        data=enhanced_buffer,
                        file_name=f"{uploaded_file.name.replace('.wav', '')}_enhanced.wav",
                        mime="audio/wav",
                        key="download_enhanced"
                    )
                    
                    # Enhanced audio metadata
                    st.subheader("Enhanced Audio Metadata")
                    display_metadata(enhanced, sample_rate)
                    
                    enhanced_dominant_freq = get_dominant_frequency(enhanced, sample_rate)
                    st.write(f"**Dominant Frequency:** {enhanced_dominant_freq:.2f} Hz")
        except Exception as e:
            st.error(f"Error enhancing audio: {str(e)}")

    st.write("---")
    st.markdown('<div class="section-header">Vocal and Instrument Separation</div>', unsafe_allow_html=True)
    st.caption("Generate two stems from a song: vocals and instruments.")

    if st.button("Separate Vocals and Instruments", use_container_width=True, key="separate_btn"):
        try:
            with st.spinner("Separating stems..."):
                use_demucs = separation_engine == "Studio (AI Demucs)" and demucs_ready
                if use_demucs:
                    try:
                        vocals, instruments = separate_vocals_and_instruments_demucs(
                            audio_data,
                            sample_rate,
                            model_name="htdemucs"
                        )
                    except Exception as demucs_error:
                        # Keep UX resilient: fall back to DSP stems if AI engine fails.
                        st.warning(
                            "Studio separation failed; using Fast (DSP) fallback. "
                            f"Reason: {str(demucs_error)}"
                        )
                        use_demucs = False
                        vocals, instruments = separate_vocals_and_instruments(audio_data, sample_rate)
                else:
                    vocals, instruments = separate_vocals_and_instruments(audio_data, sample_rate)
                vocals_buffer = save_audio_to_buffer(vocals, sample_rate)
                instruments_buffer = save_audio_to_buffer(instruments, sample_rate)

                st.session_state.vocals_buffer = vocals_buffer
                st.session_state.instruments_buffer = instruments_buffer
                engine_used = "Studio (AI Demucs)" if use_demucs else "Fast (DSP)"
                st.success(f"Separation completed using {engine_used}. Two stem files are ready.")

                stem_col1, stem_col2 = st.columns(2)
                base_name = uploaded_file.name.replace(".wav", "")

                with stem_col1:
                    st.subheader("Vocals Stem")
                    st.audio(vocals_buffer, format="audio/wav")
                    st.download_button(
                        label="Download Vocals",
                        data=vocals_buffer,
                        file_name=f"{base_name}_vocals.wav",
                        mime="audio/wav",
                        key="download_vocals"
                    )

                with stem_col2:
                    st.subheader("Instruments Stem")
                    st.audio(instruments_buffer, format="audio/wav")
                    st.download_button(
                        label="Download Instruments",
                        data=instruments_buffer,
                        file_name=f"{base_name}_instruments.wav",
                        mime="audio/wav",
                        key="download_instruments"
                    )
        except Exception as e:
            st.error(f"Error separating stems: {str(e)}")
    
    st.write("---")
    st.markdown("### Processing Notes")
    st.info("""
    - **Noise Reduction**: Removes background noise by spectral gating
    - **Band-pass Filter**: Isolates vocal frequencies (typically 80-3000 Hz)
    - **Vocal Boost**: Increases amplitude by the specified gain in dB
    - **Spectrogram**: Shows frequency content over time
    """)


if __name__ == "__main__":
    main()
