#!/usr/bin/env python3
"""
Audio Fourier Decomposition - Main Entry Point
Run this script to start the web server
"""

import os
import sys
import webbrowser
import time
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_dependencies():
    """Check if all required dependencies are installed."""
    required_packages = [
        'flask',
        'librosa',
        'numpy',
        'scipy',
        'soundfile',
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\nPlease install dependencies using:")
        print("   pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main entry point."""
    print("\n" + "="*60)
    print("🎵 Audio Fourier Decomposition")
    print("="*60 + "\n")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print("✓ All dependencies are installed\n")
    
    # Change to src directory
    src_dir = os.path.join(os.path.dirname(__file__), 'src')
    os.chdir(src_dir)
    
    print("Starting server...\n")
    print("Server Details:")
    print("  Local URL: http://localhost:8000")
    print("  Press Ctrl+C to stop the server\n")
    
    # Import and run Flask app
    try:
        from app import app
        
        # Open browser after a short delay
        def open_browser():
            time.sleep(2)
            webbrowser.open('http://localhost:8000')
        
        import threading
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
        
        # Run the Flask app
        app.run(debug=True, host='0.0.0.0', port=8000, use_reloader=False)
        
    except ImportError as e:
        print(f"❌ Error importing Flask app: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
