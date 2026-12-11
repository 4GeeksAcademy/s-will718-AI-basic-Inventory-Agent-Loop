#!/usr/bin/env python3
"""
AI-Powered Inventory Management System
A conversational interface for managing inventory through natural language.

Main entry point - choose how to run the system:
1. Full system (API + Agent): python main.py
2. API only: python api.py
3. Agent only (requires API running): OPENAI_API_KEY='sk-...' python agent.py
4. Test API: python test_api.py
"""

import sys
import subprocess
import time
import os
from pathlib import Path

def print_menu():
    print("\n" + "="*60)
    print("🤖 AI Inventory Agent System")
    print("="*60)
    print("\nChoose an option:")
    print("  1) Run full system (API + Agent)")
    print("  2) Run API server only")
    print("  3) Run Agent only (requires API running)")
    print("  4) Test API endpoints")
    print("  5) View conversation log")
    print("  0) Exit")
    print("\nEnter your choice (0-5): ", end="")

def run_full_system():
    """Run both API and Agent"""
    if not os.getenv("OPENAI_API_KEY"):
        print("\n❌ Error: OPENAI_API_KEY not set")
        print("Set it with: export OPENAI_API_KEY='sk-...'")
        return
    
    print("\n1️⃣  Starting API server...")
    api_process = subprocess.Popen(
        [sys.executable, "api.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait for API to start
    time.sleep(2)
    
    if api_process.poll() is not None:
        print("❌ Failed to start API server")
        return
    
    print("✓ API server started (PID: {})".format(api_process.pid))
    print("2️⃣  Starting Agent...\n")
    
    try:
        subprocess.run([sys.executable, "agent.py"])
    finally:
        print("\n👋 Shutting down API server...")
        api_process.terminate()
        api_process.wait(timeout=5)
        print("✓ Done")

def run_api_only():
    """Run just the API server"""
    print("\n🚀 Starting API server on http://localhost:8000")
    print("   Test it with: curl http://localhost:8000/health")
    print("   Or run: python test_api.py (in another terminal)\n")
    subprocess.run([sys.executable, "api.py"])

def run_agent_only():
    """Run just the agent"""
    if not os.getenv("OPENAI_API_KEY"):
        print("\n❌ Error: OPENAI_API_KEY not set")
        print("Set it with: export OPENAI_API_KEY='sk-...'")
        return
    subprocess.run([sys.executable, "agent.py"])

def test_api():
    """Run the test script"""
    subprocess.run([sys.executable, "test_api.py"])

def view_logs():
    """View the conversation log"""
    log_file = Path("conversation_log.csv")
    if not log_file.exists():
        print("\n📭 No conversation log found yet")
        print("   Run the agent to generate logs")
        return
    
    import csv
    print("\n" + "="*60)
    print("📋 Conversation Log")
    print("="*60 + "\n")
    
    with open(log_file) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        
        if not rows:
            print("No entries in log")
            return
        
        for i, row in enumerate(rows[-20:], start=max(1, len(rows)-19)):
            actor = row['actor'].upper()
            message = row['message'][:70]
            tool = f" [Tool: {row['tool_call']}]" if row['tool_call'] else ""
            timestamp = row['timestamp'][:19]
            
            print(f"{i:3}. [{timestamp}] {actor:6} {message}...{tool}")
        
        print(f"\n(Showing last 20 of {len(rows)} entries)")

def main():
    while True:
        print_menu()
        choice = input().strip()
        
        if choice == "1":
            run_full_system()
        elif choice == "2":
            run_api_only()
        elif choice == "3":
            run_agent_only()
        elif choice == "4":
            test_api()
        elif choice == "5":
            view_logs()
        elif choice == "0":
            print("\n👋 Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice")

if __name__ == "__main__":
    main()
