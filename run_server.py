#!/usr/bin/env python3
"""
Simple startup script for the Crop Yield Prediction System
Run this to start the API server quickly.
"""

import sys
import os
import webbrowser
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def main():
    print("🌾 AI-Powered Crop Yield Prediction System")
    print("=" * 50)
    
    try:
        from api.app import create_app
        
        # Create and configure app
        app = create_app()
        
        print("✅ Model loaded successfully!")
        print("🚀 Starting server on http://localhost:5001")
        print("📱 Web interface: file://" + str(project_root / "frontend" / "index.html"))
        print("🔍 API health: http://localhost:5001/health")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 50)
        
        # Open browser after a delay
        def open_browser():
            time.sleep(2)
            frontend_path = project_root / "frontend" / "index.html"
            webbrowser.open(f"file://{frontend_path}")
        
        import threading
        threading.Thread(target=open_browser, daemon=True).start()
        
        # Start the server
        app.run(
            host='0.0.0.0',
            port=5001,
            debug=False,
            use_reloader=False
        )
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure you have activated the virtual environment:")
        print("  source venv/bin/activate")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()