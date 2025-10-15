#!/usr/bin/env python3
"""
Quick test script for Gemini integration
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini
api_key = "AIzaSyBc70iGrHeGDRWbrLyV1mK91pbeBxiOiLU"
genai.configure(api_key=api_key)

def test_gemini():
    """Test Gemini API integration"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Test with a simple prompt
        response = model.generate_content("Hello! Can you help me with customer support?")
        
        print("Gemini API Test Successful!")
        print(f"Response: {response.text}")
        return True
        
    except Exception as e:
        print(f"Gemini API Test Failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Gemini API Integration...")
    success = test_gemini()
    
    if success:
        print("\nGemini integration is working! You can now run the main application.")
        print("Run: python main.py")
    else:
        print("\nGemini integration failed. Please check your API key and internet connection.")
