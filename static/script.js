// JavaScript for Audio Fourier Decomposition UI

let currentComponents = {};
let audioContext = new (window.AudioContext || window.webkitAudioContext)();
let currentAudioElement = null; // Track currently playing audio

// File upload handling
const uploadBox = document.getElementById('uploadBox');
const audioFile = document.getElementById('audioFile');
const loadingContainer = document.getElementById('loadingContainer');
const errorMessage = document.getElementById('errorMessage');
const originalSection = document.getElementById('originalSection');
const componentsSection = document.getElementById('componentsSection');
const parametersSection = document.getElementById('parametersSection');

// Store current parameters
let currentParams = {};

// Drag and drop
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        audioFile.files = files;
        handleFileUpload();
    }
});

// Click to upload
uploadBox.addEventListener('click', () => {
    audioFile.click();
});

audioFile.addEventListener('change', handleFileUpload);

// Initialize parameters on page load
document.addEventListener('DOMContentLoaded', loadParameters);

// File upload and processing
async function handleFileUpload() {
    const file = audioFile.files[0];
    
    if (!file) return;
    
    // Show loading
    loadingContainer.style.display = 'block';
    errorMessage.style.display = 'none';
    originalSection.style.display = 'none';
    componentsSection.style.display = 'none';
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        // Append current parameters to form data
        for (const [key, value] of Object.entries(currentParams)) {
            formData.append(key, value);
        }
        
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.error || 'Upload failed');
        }
        
        const data = await response.json();
        
        // Display results
        displayAudioInfo(data.summary);
        displayOriginalAudio();
        displayComponents(data.components);
        
        currentComponents = data.components;
        
        originalSection.style.display = 'block';
        componentsSection.style.display = 'block';
        
    } catch (error) {
        showError(error.message);
    } finally {
        loadingContainer.style.display = 'none';
    }
}

// Load and display Fourier transform parameters
async function loadParameters() {
    try {
        const response = await fetch('/api/parameters');
        const data = await response.json();
        const params = data.parameters;
        
        const parametersGrid = document.getElementById('parametersGrid');
        parametersGrid.innerHTML = '';
        
        // Initialize currentParams with default values
        for (const [paramName, paramConfig] of Object.entries(params)) {
            currentParams[paramName] = paramConfig.value;
            
            const group = document.createElement('div');
            group.className = 'parameter-group';
            
            group.innerHTML = `
                <div class="parameter-label">${paramName}</div>
                <div class="parameter-description">${paramConfig.description}</div>
                <div class="parameter-controls">
                    <input 
                        type="range" 
                        class="parameter-range" 
                        min="${paramConfig.min}" 
                        max="${paramConfig.max}" 
                        step="${paramConfig.step}" 
                        value="${paramConfig.value}"
                        data-param="${paramName}"
                        id="range-${paramName}"
                    >
                    <span class="parameter-value" id="value-${paramName}">${paramConfig.value}</span>
                </div>
                <div style="font-size: 0.75em; color: var(--text-secondary);">
                    Range: ${paramConfig.min} - ${paramConfig.max}
                </div>
            `;
            
            parametersGrid.appendChild(group);
            
            // Add event listener for range input
            const rangeInput = group.querySelector('.parameter-range');
            rangeInput.addEventListener('input', (e) => {
                const value = parseFloat(e.target.value);
                currentParams[paramName] = value;
                document.getElementById(`value-${paramName}`).textContent = value;
            });
        }
    } catch (error) {
        console.error('Error loading parameters:', error);
    }
}

// Display audio information
function displayAudioInfo(summary) {
    const infoHtml = `
        <div class="info-item">
            <div class="info-label">Duration</div>
            <div class="info-value">${summary.duration.toFixed(2)}s</div>
        </div>
        <div class="info-item">
            <div class="info-label">Sample Rate</div>
            <div class="info-value">${summary.sample_rate}Hz</div>
        </div>
        <div class="info-item">
            <div class="info-label">Samples</div>
            <div class="info-value">${summary.num_samples.toLocaleString()}</div>
        </div>
        <div class="info-item">
            <div class="info-label">RMS Energy</div>
            <div class="info-value">${summary.rms_energy.toFixed(4)}</div>
        </div>
    `;
    
    document.getElementById('audioInfo').innerHTML = infoHtml;
}

// Display original audio
function displayOriginalAudio() {
    const audioElement = document.getElementById('originalAudio');
    audioElement.src = '/api/original-audio';
}

// Display frequency components
function displayComponents(components) {
    const componentsGrid = document.getElementById('componentsGrid');
    componentsGrid.innerHTML = '';
    
    // Sort components by index
    const sortedComponents = Object.entries(components).sort((a, b) => a[1].index - b[1].index);
    
    sortedComponents.forEach(([name, data]) => {
        const card = createComponentCard(name, data);
        componentsGrid.appendChild(card);
    });
}

// Create component card
function createComponentCard(name, data) {
    const card = document.createElement('div');
    card.className = 'component-card';
    
    card.innerHTML = `
        <div class="component-header">
            <div class="component-title">${name}</div>
            <div class="component-badge">${data.freq_range} Hz</div>
        </div>
        <div class="component-spectrogram" id="spec-${name.replace(/\s+/g, '-')}"></div>
        <div class="component-controls">
            <button class="btn btn-play" onclick="playComponent('${name}')">▶ Play</button>
            <button class="btn btn-download" onclick="downloadComponent('${name}')">⬇ Download</button>
        </div>
    `;
    
    // Draw spectrogram for this component
    setTimeout(() => {
        const canvas = document.createElement('canvas');
        canvas.width = 400;
        canvas.height = 80;
        drawSpectrogram(canvas, data.spectrogram);
        document.getElementById(`spec-${name.replace(/\s+/g, '-')}`).appendChild(canvas);
    }, 0);
    
    return card;
}

// Draw spectrogram on canvas
function drawSpectrogram(canvas, spectrogramData) {
    if (!spectrogramData || spectrogramData.length === 0) return;
    
    const ctx = typeof canvas === 'string' ? document.getElementById(canvas).getContext('2d') : canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    
    // Ensure we have 2D array
    const data = Array.isArray(spectrogramData[0]) ? spectrogramData : [spectrogramData];
    
    const imageData = ctx.createImageData(width, height);
    const pixels = imageData.data;
    
    // Flatten data and find statistics for better normalization
    let allValues = [];
    for (let row of data) {
        allValues = allValues.concat(row);
    }
    
    // Filter out NaN and Infinity values
    allValues = allValues.filter(v => isFinite(v));
    
    // Calculate percentiles for better contrast
    allValues.sort((a, b) => a - b);
    const minVal = allValues[0] || 0;
    const maxVal = allValues[allValues.length - 1] || 1;
    const range = maxVal - minVal || 1;
    
    // Color mapping (perceptual colormap)
    const colormap = ['#000033', '#0000ff', '#00ffff', '#00ff00', '#ffff00', '#ff8800', '#ff0000'];
    
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const dataX = Math.floor((x / width) * data[0].length);
            const dataY = Math.floor((y / height) * data.length);
            
            let value = data[dataY] ? (data[dataY][dataX] || 0) : 0;
            
            // Normalize value to 0-1 range
            if (!isFinite(value)) value = 0;
            value = (value - minVal) / range;
            value = Math.max(0, Math.min(1, value)); // Clamp to 0-1
            
            const colorIndex = Math.min(colormap.length - 1, Math.floor(value * (colormap.length - 1)));
            const color = colormap[colorIndex];
            
            // Parse hex color
            const rgb = parseInt(color.slice(1), 16);
            const r = (rgb >> 16) & 255;
            const g = (rgb >> 8) & 255;
            const b = rgb & 255;
            
            const pixelIndex = (y * width + x) * 4;
            pixels[pixelIndex] = r;
            pixels[pixelIndex + 1] = g;
            pixels[pixelIndex + 2] = b;
            pixels[pixelIndex + 3] = 255;
        }
    }
    
    ctx.putImageData(imageData, 0, 0);
}

// Play component
function playComponent(componentName) {
    const button = event.target;
    
    // Stop any currently playing audio
    if (currentAudioElement) {
        currentAudioElement.pause();
        currentAudioElement.currentTime = 0;
        // Find and reset the button for the previously playing audio
        const playButtons = document.querySelectorAll('.btn-play');
        playButtons.forEach(btn => {
            if (btn.textContent === '⏸ Playing...') {
                btn.disabled = false;
                btn.textContent = '▶ Play';
            }
        });
    }
    
    button.disabled = true;
    button.textContent = '⏸ Playing...';
    
    fetch(`/api/component/${componentName}`)
        .then(response => response.blob())
        .then(blob => {
            const url = URL.createObjectURL(blob);
            const audio = new Audio();
            currentAudioElement = audio; // Track this as the current audio
            audio.src = url;
            
            audio.onended = () => {
                button.disabled = false;
                button.textContent = '▶ Play';
                currentAudioElement = null;
                URL.revokeObjectURL(url);
            };
            
            audio.onerror = () => {
                showError('Error playing component');
                button.disabled = false;
                button.textContent = '▶ Play';
                currentAudioElement = null;
                URL.revokeObjectURL(url);
            };
            
            audio.play();
        })
        .catch(error => {
            showError('Error fetching component: ' + error.message);
            button.disabled = false;
            button.textContent = '▶ Play';
            currentAudioElement = null;
        });
}

// Download component
function downloadComponent(componentName) {
    fetch(`/api/component/${componentName}`)
        .then(response => response.blob())
        .then(blob => {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${componentName.replace(/\s+/g, '_')}.wav`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        })
        .catch(error => showError('Error downloading component: ' + error.message));
}

// Error handling
function showError(message) {
    errorMessage.textContent = '❌ Error: ' + message;
    errorMessage.style.display = 'block';
    loadingContainer.style.display = 'none';
}

// Smooth scrolling
document.addEventListener('DOMContentLoaded', () => {
    // Initialize
    console.log('Audio Fourier Decomposition UI loaded');
});
