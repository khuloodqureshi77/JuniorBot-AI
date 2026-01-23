#!/usr/bin/env python3
"""
Startup script for the STEM Chatbot backend
"""

import os
import sys
import uvicorn
from dotenv import load_dotenv

def check_environment():
    """Check if required environment variables are set"""
    load_dotenv()
    
    required_vars = [
        "OPENAI_API_KEY",
        "SECRET_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file")
        print("You can copy env_example.txt to .env and fill in the values")
        return False
    
    return True

def main():
    """Start the server"""
    print("🚀 Starting STEM Chatbot Backend")
    print("=" * 40)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    print("✅ Environment variables configured")
    print("✅ Starting server on http://localhost:8000")
    print("✅ API documentation available at http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 40)
    
    # Start the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main() 