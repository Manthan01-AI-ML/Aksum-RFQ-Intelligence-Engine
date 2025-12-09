# setup.py
# one time setup script to initialize the system

import os
import sys
import nltk

def setup():
    print("=" * 50)
    print("Aksum RFQ Engine - Setup")
    print("=" * 50)
    
    # create directories
    print("\n1. Creating directories...")
    os.makedirs("data", exist_ok=True)
    os.makedirs("data/backups", exist_ok=True)
    print("   Done")
    
    # download nltk data
    print("\n2. Downloading NLTK data...")
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        print("   Done")
    except Exception as e:
        print(f"   Warning: {e}")
    
    # check for api key
    print("\n3. Checking API key...")
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY", "")
    if api_key and api_key != "your_gemini_api_key_here":
        print("   API key found")
    else:
        print("   WARNING: No API key found!")
        print("   Add your Gemini API key to .env file")
    
    # build faiss index
    print("\n4. Building FAISS index...")
    try:
        from src.matcher import Matcher
        matcher = Matcher()
        matcher.initialize(rebuild=True)
        print("   Done")
    except Exception as e:
        print(f"   Error: {e}")
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nNext steps:")
    print("  1. Run API: python run_api.py")
    print("  2. Run Dashboard: python run_dashboard.py")


if __name__ == "__main__":
    setup()