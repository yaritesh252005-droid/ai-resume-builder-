#!/usr/bin/env python3
import subprocess
import sys
import webbrowser
import time
import os

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['flask', 'PyPDF2', 'python-docx', 'spacy', 'sentence-transformers']
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   • {package}")
        print("\n📦 Run setup.py first to install dependencies")
        return False
    
    return True

def start_dashboard():
    """Start the dashboard server"""
    if not check_dependencies():
        return
    
    print("🚀 AI Resume Screening Dashboard")
    print("=" * 50)
    print("🔧 Starting server...")
    
    try:
        # Start Flask server in background
        server_process = subprocess.Popen([
            sys.executable, 'dashboard_server.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a moment for server to start
        time.sleep(3)
        
        # Open browser
        print("🌐 Opening dashboard in browser...")
        webbrowser.open('http://localhost:5000')
        
        print("\n✅ Dashboard is running!")
        print("📊 URL: http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server")
        
        # Wait for server process
        try:
            server_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping server...")
            server_process.terminate()
            server_process.wait()
            print("✅ Server stopped successfully!")
            
    except FileNotFoundError:
        print("❌ dashboard_server.py not found!")
        print("   Make sure all files are in the same directory")
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")

if __name__ == "__main__":
    start_dashboard()