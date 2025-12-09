# run_dashboard.py
# script to run the streamlit dashboard

import subprocess
import sys

if __name__ == "__main__":
    print("Starting Aksum RFQ Dashboard...")
    print("Dashboard will open at: http://localhost:8501")
    print("\nMake sure API is running first: python run_api.py")
    print()
    
    subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard/app.py"])