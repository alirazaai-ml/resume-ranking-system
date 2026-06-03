"""
Resume Screening System - Main Entry Point

Run this file to start the Streamlit application.
"""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    # Get the project root directory
    project_root = Path(__file__).parent
    
    # Run Streamlit app
    streamlit_app = project_root / "app" / "web.py"
    
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(streamlit_app)],
            cwd=str(project_root)
        )
    except Exception as e:
        print(f"Error starting Streamlit app: {str(e)}")
        print("Please make sure Streamlit is installed and try running:")
        print("streamlit run app/web.py")
