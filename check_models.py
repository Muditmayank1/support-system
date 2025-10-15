#!/usr/bin/env python3
"""
Check available Gemini models
"""

import google.generativeai as genai

# Configure Gemini
api_key = "AIzaSyBc70iGrHeGDRWbrLyV1mK91pbeBxiOiLU"
genai.configure(api_key=api_key)

def list_models():
    """List available models"""
    try:
        models = genai.list_models()
        print("Available models:")
        for model in models:
            print(f"- {model.name}")
            if hasattr(model, 'supported_generation_methods'):
                print(f"  Supported methods: {model.supported_generation_methods}")
        return True
    except Exception as e:
        print(f"Error listing models: {e}")
        return False

if __name__ == "__main__":
    print("Checking available Gemini models...")
    list_models()

