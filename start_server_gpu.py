"""
Wrapper script to run uvicorn with the correct Python environment.
This ensures the worker process uses the same Python as the main process.
"""
import sys
import os

# Verify we're using the GPU environment
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")

# Ensure we're in the right directory
os.chdir(r"d:\Projects\CampusAssistAI")

# Import uvicorn
import uvicorn

# Run the server
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8001,
        log_level="info"
    )
