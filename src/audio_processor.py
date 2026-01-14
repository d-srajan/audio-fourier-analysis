"""
Audio processing module for decomposing audio into different frequency components.
"""

import numpy as np
import librosa
import soundfile as sf
from scipy import signal
import json
import os
from pathlib import Path


class AudioProcessor:
    """Process audio files and decompose them into frequency components."""
    
    # Default parameters
    DEFAULT_PARAMS = {
        'n_fft': {
            'value': 2048,
            'min': 512,
            'max': 8192,
            'step': 512,
            'description': 'FFT window size (samples)'
        },
        'hop_length': {
            'value': 512,
            'min': 128,
            'max': 2048,
            'step': 128,
            'description': 'Samples between successive frames'
        },
        'n_bands': {
            'value': 5,
            'min': 3,
            'max': 8,
            'step': 1,
            'description': 'Number of frequency bands'
        },
        'filter_order': {
            'value': 4,
            'min': 2,
            'max': 8,
            'step': 1,
            'description': 'Butterworth filter order'
        }
    }
    
    def __init__(self, sr=22050, params=None):
        """Initialize the audio processor.
        
        Args:
            sr: Sample rate for loading audio
            params: Dictionary of parameters to override defaults
        """
        self.sr = sr
        self.components = {}
        self.original_audio = None
        self.stft = None
        
        # Set parameters
        self.params = {}
        for key, config in self.DEFAULT_PARAMS.items():
            self.params[key] = config['value']
        
        # Override with provided params
        if params:
            for key, value in params.items():
                if key in self.params:
                    self.params[key] = value
        
    def load_audio(self, file_path):
        """Load audio from file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Tuple of (audio_data, sample_rate)
        """
        try:
            audio, sr = librosa.load(file_path, sr=self.sr, mono=True)
            self.original_audio = audio
            self.sr = sr
            return audio, sr
        except Exception as e:
            raise Exception(f"Error loading audio file: {str(e)}")
    
    def decompose_into_bands(self, audio=None, n_bands=None):
        """Decompose audio into frequency bands using high-pass and low-pass filters.
        
        Args:
            audio: Audio signal (uses self.original_audio if None)
            n_bands: Number of frequency bands to extract (uses self.params if None)
            
        Returns:
            Dictionary of frequency bands and their data
        """
        if audio is None:
            audio = self.original_audio
        
        if n_bands is None:
            n_bands = int(self.params['n_bands'])
        else:
            n_bands = int(n_bands)
        
        if audio is None:
            raise Exception("No audio loaded")
        
        bands = {}
        filter_order = int(self.params['filter_order'])
        
        # Define frequency bands (Hz) - adaptive based on n_bands
        if n_bands == 3:
            freq_ranges = [
                (0, 500, "Bass (0-500 Hz)"),
                (500, 2000, "Mids (500-2 kHz)"),
                (2000, self.sr//2, "High (2+ kHz)")
            ]
        elif n_bands == 4:
            freq_ranges = [
                (0, 250, "Bass (0-250 Hz)"),
                (250, 1000, "Low Mids (250-1 kHz)"),
                (1000, 4000, "High Mids (1-4 kHz)"),
                (4000, self.sr//2, "High (4+ kHz)")
            ]
        else:  # 5 or more bands
            freq_ranges = [
                (0, 250, "Bass (0-250 Hz)"),
                (250, 500, "Low Mids (250-500 Hz)"),
                (500, 2000, "Mids (500-2 kHz)"),
                (2000, 4000, "High Mids (2-4 kHz)"),
                (4000, self.sr//2, "High (4+ kHz)")
            ]
            
            # Add extra bands if requested
            if n_bands > 5:
                # Split existing bands further
                for i in range(n_bands - 5):
                    # Add sub-bands in the high range
                    start = 4000 + (i * 2000)
                    end = start + 2000
                    if end > self.sr//2:
                        end = self.sr//2
                    if start < end:
                        freq_ranges.append((start, end, f"High+{i+1} ({start//1000}k-{end//1000}k Hz)"))
            
            freq_ranges = freq_ranges[:n_bands]
        
        for i, (low_freq, high_freq, label) in enumerate(freq_ranges):
            # Design band-pass filter
            nyquist = self.sr / 2
            low = max(low_freq / nyquist, 0.001)
            high = min(high_freq / nyquist, 0.999)
            
            if low >= high:
                continue
            
            # Create band-pass filter
            sos = signal.butter(filter_order, [low, high], btype='band', output='sos')
            filtered = signal.sosfilt(sos, audio)
            
            bands[label] = {
                'data': filtered.tolist(),
                'freq_range': f"{low_freq}-{high_freq}",
                'index': i
            }
        
        self.components = bands
        return bands
    
    def compute_spectrogram(self, audio=None, n_fft=None, hop_length=None):
        """Compute STFT spectrogram for visualization.
        
        Args:
            audio: Audio signal
            n_fft: FFT window size
            hop_length: Number of samples between successive frames
            
        Returns:
            Spectrogram magnitude and frequencies
        """
        if audio is None:
            audio = self.original_audio
        
        if n_fft is None:
            n_fft = int(self.params['n_fft'])
        else:
            n_fft = int(n_fft)
        if hop_length is None:
            hop_length = int(self.params['hop_length'])
        else:
            hop_length = int(hop_length)
        
        if audio is None:
            raise Exception("No audio loaded")
        
        # Compute STFT
        D = librosa.stft(audio, n_fft=n_fft, hop_length=hop_length)
        S = np.abs(D)
        
        # Convert to dB scale
        S_db = librosa.power_to_db(S**2, ref=np.max)
        
        # Get frequencies
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=n_fft)
        
        # Get time frames
        times = librosa.frames_to_time(np.arange(S_db.shape[1]), sr=self.sr, hop_length=hop_length)
        
        return S_db, freqs, times
    
    def get_component_spectrogram(self, component_data, n_fft=None, hop_length=None):
        """Get spectrogram for a specific component.
        
        Args:
            component_data: Component audio data
            n_fft: FFT window size
            hop_length: Number of samples between successive frames
            
        Returns:
            Spectrogram magnitude normalized for visualization
        """
        if n_fft is None:
            n_fft = int(self.params['n_fft'])
        else:
            n_fft = int(n_fft)
        if hop_length is None:
            hop_length = int(self.params['hop_length'])
        else:
            hop_length = int(hop_length)
        
        audio_array = np.array(component_data) if isinstance(component_data, list) else component_data
        
        D = librosa.stft(audio_array, n_fft=n_fft, hop_length=hop_length)
        S = np.abs(D)
        S_db = librosa.power_to_db(S**2, ref=np.max)
        
        # Use log scaling and normalize to 0-1 for better visualization of low-energy content
        # Apply log compression to enhance visibility of quiet parts
        S_normalized = (S_db - S_db.min()) / (S_db.max() - S_db.min() + 1e-10)
        S_normalized = np.power(S_normalized, 0.4)  # Apply gamma correction for better visibility
        
        return S_normalized.tolist()
    
    def save_component(self, component_name, output_dir):
        """Save a component as an audio file.
        
        Args:
            component_name: Name of the component
            output_dir: Directory to save the file
            
        Returns:
            Path to saved file
        """
        if component_name not in self.components:
            raise Exception(f"Component '{component_name}' not found")
        
        component_data = np.array(self.components[component_name]['data'])
        output_path = os.path.join(output_dir, f"{component_name.replace(' ', '_').replace('(', '').replace(')', '')}.wav")
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        sf.write(output_path, component_data, self.sr)
        
        return output_path
    
    def get_summary(self):
        """Get summary of audio analysis.
        
        Returns:
            Dictionary with analysis summary
        """
        if self.original_audio is None:
            return None
        
        duration = len(self.original_audio) / self.sr
        rms_energy = np.sqrt(np.mean(self.original_audio**2))
        
        return {
            'duration': duration,
            'sample_rate': self.sr,
            'num_samples': len(self.original_audio),
            'rms_energy': float(rms_energy),
            'num_components': len(self.components)
        }
    
    @staticmethod
    def get_default_parameters():
        """Get all default parameters with their configurations.
        
        Returns:
            Dictionary of parameter configurations
        """
        return AudioProcessor.DEFAULT_PARAMS
