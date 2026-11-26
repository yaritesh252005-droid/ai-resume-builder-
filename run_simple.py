#!/usr/bin/env python3
import subprocess
import sys
import webbrowser
import time
import os

def install_flask():
    """Install Flask if not available"""
    try:
        import flask
        print("✅ Flask is already installed")
        return True
    except ImportError:
        print("📦 Installing Flask...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
            print("✅ Flask installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install Flask")
            return False

def start_simple_dashboard():
    """Start the simple dashboard server"""
    print("🚀 Simple AI Resume Screening Dashboard")
    print("=" * 50)
    
    if not install_flask():
        return
    
    print("🔧 Starting server...")
    print("📄 Supports: TXT files only (no heavy dependencies!)")
    
    try:
        # Start Flask server
        server_process = subprocess.Popen([
            sys.executable, 'simple_server.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        time.sleep(3)
        
        # Open browser
        print("🌐 Opening dashboard in browser...")
        webbrowser.open('http://localhost:5000')
        
        print("\n✅ Dashboard is running!")
        print("📊 URL: http://localhost:5000")
        print("📄 Upload TXT resume files")
        print("🛑 Press Ctrl+C to stop")
        
        # Wait for server process
        try:
            server_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping server...")
            server_process.terminate()
            server_process.wait()
            print("✅ Server stopped!")
            
    except FileNotFoundError:
        print("❌ simple_server.py not found!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    start_simple_dashboard()