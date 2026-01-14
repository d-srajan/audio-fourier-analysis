"""
Flask backend server for audio decomposition UI.
"""

import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import numpy as np
from audio_processor import AudioProcessor
import io

# Get the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Initialize Flask app
app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

# Configuration
UPLOAD_FOLDER = '/tmp/audio_uploads'
OUTPUT_FOLDER = '/tmp/audio_output'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'flac', 'ogg', 'm4a', 'aiff'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Global audio processor
processor = AudioProcessor()

def allowed_file(filename):
    """Check if file has allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/api/parameters', methods=['GET'])
def get_parameters():
    """Get all Fourier transform parameters."""
    try:
        return jsonify({
            'parameters': processor.DEFAULT_PARAMS
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle audio file upload and processing."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Allowed: ' + ', '.join(ALLOWED_EXTENSIONS)}), 400
        
        # Get custom parameters if provided
        params = {}
        if request.form:
            try:
                # Parse parameter values from form data
                for param_name in processor.DEFAULT_PARAMS.keys():
                    if param_name in request.form:
                        value = request.form.get(param_name, type=float)
                        # Clamp value within allowed range
                        param_config = processor.DEFAULT_PARAMS[param_name]
                        clamped_value = max(param_config['min'], min(value, param_config['max']))
                        # Convert to int if the parameter requires it
                        params[param_name] = int(clamped_value)
            except ValueError:
                pass  # Use default values if parsing fails
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Load and process audio with custom parameters
        audio, sr = processor.load_audio(file_path)
        
        # Update processor parameters if custom ones provided
        if params:
            for key, value in params.items():
                processor.params[key] = value
        
        # Decompose into frequency bands
        components = processor.decompose_into_bands()
        
        # Get summary
        summary = processor.get_summary()
        
        # Prepare response with component spectrograms
        response_components = {}
        for comp_name, comp_data in components.items():
            spectrogram = processor.get_component_spectrogram(comp_data['data'])
            response_components[comp_name] = {
                'freq_range': comp_data['freq_range'],
                'spectrogram': spectrogram,
                'index': comp_data['index']
            }
        
        return jsonify({
            'success': True,
            'summary': summary,
            'components': response_components,
            'file': filename
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/component/<component_name>', methods=['GET'])
def get_component(component_name):
    """Get audio data for a specific component."""
    try:
        if component_name not in processor.components:
            return jsonify({'error': 'Component not found'}), 404
        
        component_data = np.array(processor.components[component_name]['data'])
        
        # Create audio file in memory
        import soundfile as sf
        audio_buffer = io.BytesIO()
        sf.write(audio_buffer, component_data, processor.sr, format='WAV')
        audio_buffer.seek(0)
        
        return send_file(
            audio_buffer,
            mimetype='audio/wav',
            as_attachment=True,
            download_name=f"{component_name.replace(' ', '_')}.wav"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/original-audio', methods=['GET'])
def get_original_audio():
    """Get the original audio file."""
    try:
        if processor.original_audio is None:
            return jsonify({'error': 'No audio loaded'}), 404
        
        import soundfile as sf
        audio_buffer = io.BytesIO()
        sf.write(audio_buffer, processor.original_audio, processor.sr, format='WAV')
        audio_buffer.seek(0)
        
        return send_file(
            audio_buffer,
            mimetype='audio/wav',
            as_attachment=True,
            download_name='original_audio.wav'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/spectrogram', methods=['GET'])
def get_spectrogram():
    """Get original audio spectrogram."""
    try:
        if processor.original_audio is None:
            return jsonify({'error': 'No audio loaded'}), 404
        
        S_db, freqs, times = processor.compute_spectrogram()
        
        # Apply gamma correction for better visualization of low-energy content
        S_normalized = (S_db - S_db.min()) / (S_db.max() - S_db.min() + 1e-10)
        S_normalized = np.power(S_normalized, 0.4)  # Gamma correction
        
        return jsonify({
            'spectrogram': S_normalized.tolist(),
            'frequencies': freqs.tolist(),
            'times': times.tolist()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
