# Sound Signal Analyzer Development Configuration

[Development Guide]

## Project Setup for Development

### Prerequisites
- Python 3.8+
- Git
- Virtual Environment

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/soundanalyzer/sound-signal-analyzer.git
cd sound-signal-analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (including dev dependencies)
pip install -r requirements.txt
pip install -e ".[dev]"  # Install in editable mode with dev dependencies
```

## Code Style and Quality

### Code Formatting
Uses Black for code formatting:
```bash
black *.py
```

### Linting
Uses flake8 for linting:
```bash
flake8 *.py --max-line-length=100 --ignore=E203,W503
```

### Type Checking
Uses mypy for type annotations:
```bash
mypy *.py --ignore-missing-imports
```

### Running All Checks
```bash
black *.py && flake8 *.py && mypy *.py
```

## Testing

### Run Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=sound --cov-report=html
```

### Run Specific Test
```bash
pytest tests/test_dsp.py -v
```

## Documentation

### Build Sphinx Docs
```bash
cd docs
make html
open _build/html/index.html
```

## Module Development

### Adding New DSP Function

1. Add function to dsp.py with:
   - Clear docstring
   - Type hints
   - Input validation
   - Error handling

2. Example template:
```python
def new_function(audio_data: np.ndarray, param: float) -> np.ndarray:
    \"\"\"
    Brief description.
    
    Args:
        audio_data: Audio samples
        param: Parameter description
        
    Returns:
        Processed audio data
        
    Raises:
        ValueError: If parameters are invalid
    \"\"\"
    # Implementation
    return result
```

3. Add tests in tests/test_dsp.py
4. Update CLI if needed
5. Update documentation

### Adding New CLI Command

1. Add argument in cli.py
2. Add handler function
3. Add to main() switch
4. Update help text
5. Test manually

### Adding Database Feature

1. Add method to Database class
2. Create/update SQL tables if needed
3. Add example usage
4. Update documentation

## Directory Structure for Development

```
sound-signal-analyzer/
├── dsp.py                 # Core DSP functions
├── cli.py                 # CLI interface
├── app.py                 # Streamlit app
├── database.py            # Database module
├── setup.py               # Setup script
├── examples.py            # Usage examples
├── requirements.txt       # Dependencies
├── pyproject.toml        # Project config
├── tests/
│   ├── __init__.py
│   ├── test_dsp.py
│   ├── test_cli.py
│   ├── test_database.py
│   └── conftest.py
├── docs/
│   ├── index.rst
│   ├── api.rst
│   ├── usage.rst
│   └── conf.py
├── samples/              # Sample audio files
├── output/               # Output files
└── .gitignore
```

## Debugging

### Enable Debug Output
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Debug CLI
```bash
python -m pdb cli.py input.wav
```

### Debug Streamlit
```bash
streamlit run app.py --logger.level=debug
```

### Print Audio Data
```python
import numpy as np
print(f"Shape: {audio.shape}")
print(f"Min: {np.min(audio)}, Max: {np.max(audio)}")
print(f"RMS: {np.sqrt(np.mean(audio**2))}")
```

## Performance Optimization

### Profile Code
```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Code to profile
enhance_audio(audio, sample_rate)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative').print_stats(10)
```

### Memory Usage
```python
import tracemalloc
tracemalloc.start()

# Code to analyze
enhance_audio(audio, sample_rate)

current, peak = tracemalloc.get_traced_memory()
print(f"Current: {current / 1024 / 1024:.1f} MB")
print(f"Peak: {peak / 1024 / 1024:.1f} MB")
```

## Release Checklist

- [ ] All tests pass
- [ ] Code formatted with black
- [ ] No flake8 warnings
- [ ] No mypy errors
- [ ] Documentation updated
- [ ] Version bumped in pyproject.toml
- [ ] Changelog updated
- [ ] Tests for new features added
- [ ] README updated if needed
- [ ] Examples updated if needed

## Git Workflow

### Feature Branch
```bash
git checkout -b feature/feature-name
# ... make changes ...
git add .
git commit -m "Add feature description"
git push origin feature/feature-name
```

### Pull Request
1. Push feature branch
2. Create pull request on GitHub
3. Pass all checks
4. Get code review
5. Merge to main

## Useful Commands

```bash
# Check Python version
python --version

# List installed packages
pip list

# Upgrade package
pip install --upgrade package-name

# Check imports
python -c "import dsp; print(dir(dsp))"

# Run single test
pytest tests/test_dsp.py::test_compute_fft -v

# Generate requirements from imports
pipreqs .

# Dry run installation
pip install --dry-run -r requirements.txt

# Check code size
wc -l *.py

# Find TODOs
grep -r "TODO" *.py
```

## Contributing Guidelines

1. Fork repository
2. Create feature branch
3. Make changes with:
   - Clear commit messages
   - Tests for new features
   - Documentation updates
   - Code following style guide

4. Run full test suite
5. Submit pull request
6. Respond to review comments

## Common Issues During Development

### Issue: Import errors after editing modules
**Solution**: Restart Python interpreter or Streamlit server

### Issue: Database locked
**Solution**: Ensure only one process accesses database at a time

### Issue: Audio format not recognized
**Solution**: Test with: `soundfile.available_subtypes('PCM_16')`

### Issue: Streamlit cache issues
**Solution**: Use `--logger.level=debug` to diagnose

## Performance Benchmarks

Target performance metrics:
- FFT 1-second audio: < 50ms
- Full enhancement pipeline: < 200ms
- Database insert: < 10ms
- Filter application: < 100ms

## Resources

- NumPy Docs: https://numpy.org/doc/
- SciPy Signal: https://docs.scipy.org/doc/scipy/reference/signal.html
- Matplotlib: https://matplotlib.org/
- Streamlit: https://docs.streamlit.io/
- Python Docs: https://docs.python.org/3/

## Contact

For development questions or contributions, reach out to the team at:
contact@soundanalyzer.com
