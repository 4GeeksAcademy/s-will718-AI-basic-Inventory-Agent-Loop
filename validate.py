#!/usr/bin/env python3
"""
Validation script to verify the system is properly configured and ready to run.
"""

import sys
import os
import subprocess
from pathlib import Path

def check(condition, message):
    """Print a check result"""
    status = "✓" if condition else "✗"
    print(f"  {status} {message}")
    return condition

def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def validate():
    """Run all validation checks"""
    print_section("🔍 System Validation")
    
    all_ok = True
    
    # Check Python version
    print("1. Python Installation")
    python_version = sys.version_info
    if check(python_version.major == 3 and python_version.minor >= 15,
             f"Python 3.15+ installed (found {python_version.major}.{python_version.minor}.{python_version.micro})"):
        pass
    else:
        all_ok = False
    
    # Check required files
    print("\n2. Required Files")
    required_files = ["api.py", "agent.py", "test_api.py", "run.py"]
    for file in required_files:
        path = Path(file)
        if check(path.exists(), f"{file} exists"):
            pass
        else:
            all_ok = False
    
    # Check dependencies
    print("\n3. Required Python Packages")
    required_packages = {
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "openai": "OpenAI",
        "httpx": "httpx",
        "pydantic": "Pydantic"
    }
    
    for package, name in required_packages.items():
        try:
            __import__(package)
            check(True, f"{name} installed")
        except ImportError:
            check(False, f"{name} NOT installed (run: uv sync)")
            all_ok = False
    
    # Check OpenAI API key
    print("\n4. Configuration")
    has_api_key = "OPENAI_API_KEY" in os.environ
    if check(has_api_key, "OPENAI_API_KEY environment variable is set"):
        # Check if it looks valid
        api_key = os.environ.get("OPENAI_API_KEY", "")
        if check(api_key.startswith("sk-"), "API key appears to be in correct format (starts with sk-)"):
            pass
        else:
            all_ok = False
    else:
        all_ok = False
        print("\n     ⚠️  Set your OpenAI API key with:")
        print("     export OPENAI_API_KEY='sk-...'")
    
    # Check data files (optional)
    print("\n5. Data Files (Auto-created if missing)")
    data_files = ["products.csv", "conversation_log.csv"]
    for file in data_files:
        path = Path(file)
        status = "exists" if path.exists() else "will be created on first run"
        print(f"  ℹ️  {file}: {status}")
    
    # Network connectivity (if API key is set)
    if has_api_key:
        print("\n6. Network & API Connectivity")
        
        # Test OpenAI connection
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            # We won't actually make a call, just verify the client initializes
            check(True, "OpenAI client initialized successfully")
        except Exception as e:
            check(False, f"OpenAI client error: {str(e)}")
            all_ok = False
        
        # Check if httpx can be imported
        try:
            import httpx
            check(True, "HTTP client (httpx) is ready")
        except:
            check(False, "HTTP client not available")
            all_ok = False
    
    # Summary
    print_section("📋 Summary")
    
    if all_ok and "OPENAI_API_KEY" in os.environ:
        print("✅ All checks passed! The system is ready to run.\n")
        print("Quick start commands:\n")
        print("  1. Full system (API + Agent):")
        print("     python run.py\n")
        print("  2. Interactive menu:")
        print("     python main.py\n")
        print("  3. Test API endpoints:")
        print("     python test_api.py")
        return True
    else:
        print("⚠️  Some checks failed. See above for details.\n")
        
        if "OPENAI_API_KEY" not in os.environ:
            print("❌ MISSING: OpenAI API key")
            print("\n   Set it with:")
            print("     export OPENAI_API_KEY='sk-your-key-here'\n")
            print("   Get a key at: https://platform.openai.com/api-keys\n")
        
        print("   Then run validation again:")
        print("     python validate.py")
        return False

if __name__ == "__main__":
    success = validate()
    sys.exit(0 if success else 1)
