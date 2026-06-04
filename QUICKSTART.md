"""
INSTALLATION AND QUICK START GUIDE
===================================

This guide will help you install and run the Sound Signal Analyzer project.

PREREQUISITES
=============
- Python 3.8 or higher
- pip (Python package manager)
- Terminal/Command line access

INSTALLATION STEPS
==================

1. NAVIGATE TO PROJECT DIRECTORY
   
   cd /Users/ankushrai/Downloads/wdt/sound_project


2. CREATE AND ACTIVATE VIRTUAL ENVIRONMENT (RECOMMENDED)

   macOS/Linux:
   python3 -m venv venv
   source venv/bin/activate
   
   Windows:
   python -m venv venv
   venv\Scripts\activate


3. INSTALL DEPENDENCIES

   pip install -r requirements.txt


4. INITIALIZE PROJECT (OPTIONAL)

   python setup.py
   
   This will:
   - Verify all dependencies are installed
   - Create project directories (samples, output, logs)
   - Initialize the SQLite database


QUICK START
===========

OPTION 1: COMMAND-LINE INTERFACE (CLI)
-------

Analyze a .wav file:
    python cli.py your_audio.wav

Enhance audio and save:
    python cli.py your_audio.wav --enhance --output enhanced.wav

View help:
    python cli.py --help


OPTION 2: STREAMLIT WEB APPLICATION
-----------

Start the app:
    streamlit run app.py

The app will automatically open in your web browser at:
    http://localhost:8501

Features:
- Upload audio files with drag & drop
- View audio metadata and analysis
- Real-time waveform and spectrum visualization
- Audio enhancement with customizable settings
- Side-by-side comparison
- Download processed audio


OPTION 3: PYTHON SCRIPTING
------------------

Run example scripts:
    python examples.py

Use in your own code:
    from dsp import enhance_audio, compute_fft
    import soundfile as sf
    
    # Load audio
    audio, sr = sf.read('input.wav')
    
    # Enhance
    enhanced = enhance_audio(audio, sr)
    
    # Save
    sf.write('output.wav', enhanced, sr)


OPTION 4: DATABASE OPERATIONS
------------------

Use the database module:
    from database import Database
    
    db = Database('audio.db')
    db.create_tables()
    
    audio_id = db.insert_audio_file('sample.wav', 5.5, 44100, 480000)
    db.insert_processing_result(audio_id, 440.0, 0.25, enhanced=True)
    
    results = db.get_all_results()
    db.close()


PROJECT STRUCTURE
=================

sound_project/
├── dsp.py              - Digital Signal Processing functions
│                         • FFT computation
│                         • Band-pass filtering
│                         • Vocal boosting
│                         • Noise reduction
│
├── cli.py              - Command-line interface
│                         • File loading and analysis
│                         • Audio enhancement
│                         • Metadata display
│
├── app.py              - Streamlit web application
│                         • Interactive UI
│                         • Real-time visualization
│                         • File upload/download
│
├── database.py         - SQLite database module
│                         • Audio metadata storage
│                         • Processing results tracking
│                         • Query capabilities
│
├── setup.py            - Project initialization script
│                         • Dependency checking
│                         • Database setup
│
├── examples.py         - Example usage demonstrations
│                         • Basic analysis
│                         • Filtering examples
│                         • Database operations
│
├── requirements.txt    - Python package dependencies
├── .gitignore         - Git ignore file
├── README.md          - Full project documentation
└── QUICKSTART.md      - This file


DEPENDENCIES OVERVIEW
=====================

numpy              - Numerical computing library
scipy              - Scientific computing (FFT, filtering)
matplotlib         - Data visualization
soundfile          - Audio file I/O
streamlit          - Web application framework
tqdm               - Progress bars
colorama           - Colored terminal output


COMMON ISSUES AND SOLUTIONS
===========================

ISSUE: "ModuleNotFoundError: No module named 'numpy'"

SOLUTION:
    pip install -r requirements.txt

Or install individually:
    pip install numpy scipy matplotlib soundfile streamlit tqdm colorama


ISSUE: Streamlit app won't start

SOLUTION:
    streamlit run app.py --logger.level=debug

Or try:
    pip install --upgrade streamlit


ISSUE: Audio file not loading

SOLUTION:
    - Ensure file is in WAV format
    - Check file path is correct
    - Verify file is not corrupted
    
    Try converting with FFmpeg:
    ffmpeg -i input.mp3 -acodec pcm_s16le -ar 44100 output.wav


ISSUE: "Permission denied" error

SOLUTION:
    chmod +x cli.py
    chmod +x app.py
    chmod +x examples.py


ISSUE: Database locked error

SOLUTION:
    - Only one app instance should access database at a time
    - Delete audio.db and reinitialize:
      python setup.py


EXAMPLES
========

Example 1: Analyze audio file
    python cli.py sample.wav

Example 2: Enhance and save audio
    python cli.py sample.wav --enhance --output enhanced.wav

Example 3: Use in Python script
    import numpy as np
    from dsp import enhance_audio
    import soundfile as sf
    
    audio, sr = sf.read('input.wav')
    enhanced = enhance_audio(audio, sr)
    sf.write('output.wav', enhanced, sr)

Example 4: Database usage
    python examples.py

Example 5: Start web app
    streamlit run app.py


DEACTIVATING VIRTUAL ENVIRONMENT
=================================

When done, deactivate the virtual environment:

    deactivate


UPGRADING DEPENDENCIES
======================

Update all packages to latest versions:

    pip install --upgrade -r requirements.txt


UNINSTALLING PROJECT PACKAGES
==============================

To uninstall all project dependencies:

    pip uninstall -r requirements.txt -y

Or deactivate and remove the virtual environment:

    deactivate
    rm -rf venv


PERFORMANCE TIPS
================

1. Use CLI for batch processing of multiple files
2. Use Streamlit app for interactive analysis
3. Close unused file handles in scripts
4. For large audio files (>100MB), consider chunked processing
5. Database queries are O(1) for file lookup


NEXT STEPS
==========

1. Read README.md for detailed API documentation
2. Run examples.py to see all features in action
3. Explore the docstrings in each module:
   python -c "import dsp; help(dsp.enhance_audio)"

4. Create your own audio processing script
5. Deploy the Streamlit app for sharing


FOR MORE HELP
=============

- Check docstrings: python -c "from dsp import *; help(compute_fft)"
- Review code comments in each module
- Check examples.py for usage patterns
- Review README.md for API reference


SUPPORT CONTACTS
================

For issues or questions:
1. Check this guide
2. Review README.md
3. Check code docstrings and comments
4. Review examples.py


TROUBLESHOOTING CHECKLIST
==========================

□ Python 3.8+ installed?          python --version
□ Requirements installed?          pip list | grep -E "numpy|scipy|streamlit"
□ Project directory correct?       pwd
□ Audio file exists?               ls -la input.wav
□ Virtual environment active?      which python
□ Database initialized?            python setup.py


KEYBOARD SHORTCUTS
==================

Streamlit App:
- 'r' to rerun the app
- Ctrl+C to stop the server
- 'q' to quit

CLI:
- Ctrl+C to cancel operation


VERSION INFORMATION
===================

Project Version: 1.0.0
Python Minimum: 3.8.0
Created: May 2026
License: MIT


====================================================================
For full documentation, see README.md
For code examples, see examples.py
====================================================================
"""
