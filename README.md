# 🎵 Audio Fourier Decomposition

A web-based tool for analyzing and decomposing audio files into their frequency components using Fourier Transform techniques. Built with Flask and Python audio processing libraries.

![Audio Fourier Decomposition](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

- **🎼 Frequency Band Decomposition**: Split audio into customizable frequency bands (Bass, Mids, High)
- **📊 Spectrogram Visualization**: Visual representation of frequency content over time
- **🎚️ Adjustable Parameters**: Fine-tune FFT window size, hop length, filter order, and number of bands
- **🎧 Component Playback**: Listen to individual frequency components
- **💾 Export Capability**: Download isolated frequency bands as WAV files
- **🎨 Modern UI**: Clean, light-themed interface with drag-and-drop file upload
- **🔊 Single Audio Playback**: Automatic interruption of previous audio when playing new components

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/audio-fourier-analysis.git
cd audio-fourier-analysis
```

2. **Create a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python3 run.py
```

5. **Open your browser**
Navigate to `http://localhost:8000`

## 📖 Usage

1. **Adjust Parameters** (optional)
   - **n_fft**: FFT window size (512-8192 samples)
   - **hop_length**: Samples between frames (128-2048)
   - **n_bands**: Number of frequency bands (3-8)
   - **filter_order**: Butterworth filter order (2-8)

2. **Upload Audio File**
   - Drag and drop or click to select
   - Supported formats: WAV, MP3, FLAC, OGG, M4A, AIFF

3. **Analyze Results**
   - View audio information (duration, sample rate, RMS energy)
   - Play original audio
   - Examine frequency components with spectrograms

4. **Interact with Components**
   - **Play**: Listen to isolated frequency bands
   - **Download**: Export components as WAV files

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Audio Processing**: 
  - librosa (audio analysis)
  - scipy (signal processing filters)
  - soundfile (audio I/O)
  - numpy (numerical operations)
- **Frontend**:
  - Vanilla JavaScript
  - HTML5 Canvas (spectrogram rendering)
  - CSS3 (responsive design)

## 📁 Project Structure

```
audio-fourier-analysis/
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── src/
│   ├── app.py             # Flask application and API routes
│   └── audio_processor.py # Audio processing and FFT logic
├── templates/
│   └── index.html         # Main UI template
├── static/
│   ├── script.js          # Frontend JavaScript
│   └── style.css          # Styling
├── data/                  # Sample audio files (optional)
└── tests/                 # Unit tests
```

## 🔬 How It Works

### Frequency Decomposition

The application uses **Butterworth bandpass filters** to isolate specific frequency ranges:

1. **Audio Loading**: Files are loaded using librosa at a configurable sample rate
2. **Band Definition**: Frequency spectrum is divided into N bands (e.g., 0-250Hz, 250-500Hz, etc.)
3. **Filtering**: Each band is extracted using scipy's digital filter implementation
4. **Analysis**: Short-Time Fourier Transform (STFT) is applied for visualization

### Fourier Transform

The visualization uses **STFT** (Short-Time Fourier Transform):
- Windows the audio signal into overlapping frames
- Applies FFT to each frame
- Converts magnitude to decibel scale
- Applies gamma correction for better visibility

## 🎯 Use Cases

- **Music Production**: Isolate and analyze specific frequency ranges
- **Audio Engineering**: Identify problematic frequencies
- **Education**: Learn about frequency content in audio
- **Sound Design**: Extract and manipulate frequency components
- **Research**: Analyze acoustic properties of recordings

## 🔮 Future Enhancements

- Real-time audio input processing
- Interactive mixing with mute/solo controls
- Waveform visualization (time domain)
- Batch processing multiple files
- Additional filter types (FIR, Chebyshev)
- Machine learning-based source separation
- Export analysis data (JSON/CSV)
- Preset management for different audio types

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [librosa](https://librosa.org/) - Audio analysis library
- [scipy](https://scipy.org/) - Scientific computing library
- [Flask](https://flask.palletsprojects.com/) - Web framework

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

Made with ❤️ for audio enthusiasts and signal processing nerds
