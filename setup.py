#!/usr/bin/env python3
import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    
    packages = [
        "PyPDF2==3.0.1",
        "python-docx==0.8.11",
        "spacy==3.7.2",
        "sentence-transformers==2.2.2",
        "scikit-learn==1.3.2",
        "pandas==2.1.4",
        "numpy==1.24.3",
        "faiss-cpu==1.7.4",
        "transformers==4.35.2",
        "torch==2.1.1",
        "textblob==0.17.1",
        "nltk==3.8.1",
        "chromadb==0.4.18"
    ]
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
    
    # Download spaCy model
    print("\n📥 Downloading spaCy language model...")
    try:
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("✅ spaCy model downloaded successfully!")
    except subprocess.CalledProcessError:
        print("❌ Failed to download spaCy model")

def create_sample_folder():
    """Create sample folder structure"""
    sample_folder = "sample_resumes"
    if not os.path.exists(sample_folder):
        os.makedirs(sample_folder)
        print(f"📁 Created {sample_folder} folder")
        print(f"   Place your PDF/DOCX resume files in this folder")

def main():
    print("🚀 AI Resume Screening System Setup")
    print("="*50)
    
    # Install packages
    install_requirements()
    
    # Create sample folder
    create_sample_folder()
    
    print("\n✅ Setup completed!")
    print("\n🎯 Next steps:")
    print("1. Place resume files (PDF/DOCX) in the 'sample_resumes' folder")
    print("2. Run: python main.py")
    print("3. Choose option 1 to parse resumes")
    print("4. Start screening candidates!")

if __name__ == "__main__":
    main()