"""Start the Flask API and the Streamlit dashboard together: python app.py"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    api = subprocess.Popen([sys.executable, "-m", "backend.flask_app"], cwd=ROOT)
    time.sleep(2)
    ui = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "frontend/streamlit_app.py"], cwd=ROOT)
    try:
        while api.poll() is None and ui.poll() is None:
            time.sleep(1)
        print("A service stopped. Check the messages above.")
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        for process in (api, ui):
            process.terminate()


if __name__ == "__main__":
    main()
