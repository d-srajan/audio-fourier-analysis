# 🎵 Audio Fourier Decomposition

A web-based application that decomposes audio files into different frequency components using Fourier analysis. This tool helps you understand the frequency spectrum and separate different components of audio recordings.

## Features

- **Audio Upload**: Support for multiple audio formats (WAV, MP3, FLAC, OGG, M4A, AIFF)
- **Frequency Decomposition**: Automatically splits audio into 5 frequency bands:
  - Bass (0-250 Hz)
  - Low Mids (250-500 Hz)
  - Mids (500-2 kHz)
  - High Mids (2-4 kHz)
  - High (4+ kHz)
- **Visualization**: Real-time spectrograms for original audio and each component
- **Audio Playback**: Play individual components directly in the browser
- **Download**: Export individual frequency components as WAV files
- **Beautiful UI**: Modern, dark-themed interface with responsive design

## Project Structure

```
audio-fourier-analysis/
├── src/
│   ├── __init__.py
│   ├── app.py                 # Flask backend server
│   └── audio_processor.py     # Audio processing module
├── templates/
│   └── index.html            # Main HTML page
├── static/
│   ├── style.css             # CSS styling
│   └── script.js             # Frontend JavaScript
├── tests/
│   └── __init__.py
├── data/                      # Place audio files here for analysis
├── output/                    # Output components saved here
├── requirements.txt           # Python dependencies
├── run.py                     # Main entry point script
└── README.md                  # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download the project** (if not already done)

2. **Install Python dependencies**:

   Option A - Using the provided virtual environment (recommended):
   ```bash
   # Activate the py-hippo virtual environment if you created it
   source ~/Documents/py-hippo/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

   Option B - Using a new virtual environment:
   ```bash
   cd ~/Documents/audio-fourier-analysis
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Running the Application

### Quick Start

From the project root directory:

```bash
# Activate your Python environment first
source ~/Documents/py-hippo/bin/activate

# Navigate to the project directory
cd ~/Documents/audio-fourier-analysis

# Run the application
python run.py
```

The application will:
- Start the Flask server on `http://localhost:5000`
- Automatically open your default browser
- Display the audio decomposition interface

### Manual Server Start

If the browser doesn't open automatically:

```bash
# Make sure you're in the project directory with your virtual environment activated
python src/app.py
```

Then open your browser and navigate to: `http://localhost:5000`

## Usage

1. **Upload Audio File**:
   - Click on the upload area or drag and drop an audio file
   - Supported formats: WAV, MP3, FLAC, OGG, M4A, AIFF
   - Maximum file size: 100 MB

2. **View Analysis**:
   - Once uploaded, you'll see:
     - Audio information (duration, sample rate, etc.)
     - Original audio spectrogram
     - Frequency component breakdown

3. **Interact with Components**:
   - **Play**: Click the play button to listen to individual frequency components
   - **Download**: Download each component as a separate WAV file
   - **Visualize**: See the spectrogram of each frequency band

## Technical Details

### Audio Processing

The application uses several Python libraries for audio analysis:

- **librosa**: Audio loading and STFT computation
- **scipy**: Digital signal processing (filtering, Fourier transforms)
- **numpy**: Numerical computations
- **soundfile**: Audio file I/O

### Frequency Bands

Audio is decomposed into 5 frequency bands using Butterworth band-pass filters:

- **Bass**: 0-250 Hz (low frequencies, drums, bass instruments)
- **Low Mids**: 250-500 Hz (body of instruments)
- **Mids**: 500-2 kHz (main vocal range, clear sound)
- **High Mids**: 2-4 kHz (presence, clarity, consonants)
- **High**: 4+ kHz (brightness, cymbals, sibilants)

### Backend

- **Flask**: Lightweight web framework for HTTP API
- **Python**: Core processing language

### Frontend

- **HTML/CSS/JavaScript**: Interactive web interface
- **Chart.js**: Spectrogram visualization (via Canvas)
- **Canvas API**: Real-time audio waveform and spectrogram rendering

## API Endpoints

The backend provides these REST API endpoints:

- `POST /api/upload` - Upload and process audio file
- `GET /api/component/<name>` - Get audio data for a specific frequency component
- `GET /api/original-audio` - Get the original audio file
- `GET /api/spectrogram` - Get spectrogram data for original audio

## Examples

### Analyzing Music

Upload a song to see how the different instruments are distributed across frequency bands:
- Bass guitar and kick drum will appear strongly in the Bass band
- Vocals will appear in the Mids and High Mids bands
- Cymbals and hi-hats will appear in the High band

### Voice Analysis

Upload a speech recording to see:
- Fundamental frequency in the Low Mids and Mids bands
- Consonants and sibilants in the High Mids and High bands
- Overall vocal character distribution

## Troubleshooting

### "No module named 'librosa'"
Install the missing package:
```bash
pip install librosa
```

### Port 5000 already in use
The application uses port 5000 by default. If it's in use:
- Close other applications using that port
- Or modify `run.py` to use a different port

### Audio file not uploading
- Check file size (max 100 MB)
- Verify file format is supported
- Try a different audio file

## Future Enhancements

Possible improvements for the project:

- [ ] Support for more advanced source separation (vocals, instruments)
- [ ] Real-time audio visualization during playback
- [ ] Export analysis as PDF report
- [ ] Comparison of multiple audio files
- [ ] Custom frequency band configuration
- [ ] Batch processing multiple files
- [ ] Audio effects and equalization based on components

## License

This project is open source and available for educational and personal use.

## Credits

- Built with Flask, librosa, and scipy
- UI inspired by modern music production software
- Fourier analysis techniques based on digital signal processing fundamentals

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all dependencies are installed correctly
3. Ensure your audio file format is supported
4. Check browser console for detailed error messages

---

**Enjoy analyzing audio with Fourier decomposition!** 🎵
