"""
Startup script for IngredientSpy Frontend
"""

import subprocess
import sys
import os

def main():
    """Start the Streamlit frontend"""
    try:
        # Change to frontend directory
        frontend_dir = os.path.join(os.path.dirname(__file__), 'frontend')
        
        # Start Streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port', '8501',
            '--server.address', '0.0.0.0'
        ], cwd=frontend_dir)
        
    except KeyboardInterrupt:
        print("\nShutting down frontend...")
    except Exception as e:
        print(f"Error starting frontend: {e}")

if __name__ == "__main__":
    main()
