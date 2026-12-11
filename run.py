#!/usr/bin/env python3
"""
Quick start script to run the inventory agent.
This script starts both the API server and the agent in the right order.
"""

import subprocess
import sys
import time
import signal
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

def wait_for_api(max_retries=10):
    """Wait for API to become ready"""
    import httpx
    for i in range(max_retries):
        try:
            client = httpx.Client(timeout=2.0)
            response = client.get("http://localhost:8000/health")
            if response.status_code == 200:
                return True
        except:
            pass
        print(f"  Waiting for API... ({i+1}/{max_retries})")
        time.sleep(1)
    return False

def main():
    print("\n" + "="*60)
    print("🚀 AI Inventory Agent System Startup")
    print("="*60 + "\n")
    
    # Check GROQ_API_KEY
    import os
    if not os.getenv("GROQ_API_KEY"):
        print("❌ Error: GROQ_API_KEY environment variable not set")
        print("\nSet it with:")
        print("  export GROQ_API_KEY='gsk-...'")
        print("\nOr add to .env file:")
        print("  GROQ_API_KEY=gsk-...")
        print("\nGet a free key at: https://console.groq.com/keys")
        sys.exit(1)
    
    print("✓ GROQ_API_KEY is set\n")
    
    # Start API server
    print("1️⃣  Starting FastAPI server...")
    api_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for API to be ready
    if not wait_for_api():
        print("❌ Failed to start API server")
        api_process.kill()
        sys.exit(1)
    
    print("✓ API server is running at http://localhost:8000\n")
    
    # Start agent
    print("2️⃣  Starting AI Agent...")
    print("-" * 60)
    
    try:
        agent_process = subprocess.run([sys.executable, "agent.py"])
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
    finally:
        # Clean up
        api_process.terminate()
        api_process.wait(timeout=5)

if __name__ == "__main__":
    main()

