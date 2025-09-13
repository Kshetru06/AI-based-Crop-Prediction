#!/usr/bin/env python3
"""
Production startup script for the Crop Yield Prediction System
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def main():
    # Set production environment
    os.environ['FLASK_ENV'] = 'production'
    
    try:
        from api.app import create_app
        
        # Create app
        app = create_app()
        
        # Get port from environment (for deployment platforms)
        port = int(os.environ.get('PORT', 5001))
        
        print(f"🌾 Starting Crop Yield Prediction System on port {port}")
        print("🚀 Production mode")
        
        # Start the server
        app.run(
            host='0.0.0.0',
            port=port,
            debug=False
        )
        
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()