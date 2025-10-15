# Gemini API Key Setup Instructions

## Getting a Valid Gemini API Key

The API key you provided (`AIzaSyBc70iGrHeGDRWbrLyV1mK9`) appears to be incomplete or invalid. Here's how to get a proper Gemini API key:

### Step 1: Go to Google AI Studio
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account

### Step 2: Create API Key
1. Click "Create API Key"
2. Choose "Create API key in new project" or select existing project
3. Copy the generated API key (it should be longer and complete)

### Step 3: Update the Application
1. Replace the API key in `main.py` line 38:
   ```python
   genai.configure(api_key="YOUR_COMPLETE_API_KEY_HERE")
   ```

2. Or create a `.env` file with:
   ```
   GEMINI_API_KEY=YOUR_COMPLETE_API_KEY_HERE
   DATABASE_URL=sqlite:///./customer_support.db
   DEBUG=True
   ```

### Step 4: Test the Integration
Run the test script to verify:
```bash
python test_gemini.py
```

## Alternative: Use Mock Responses

If you want to test the system without a valid API key, I can create a mock version that simulates AI responses for demonstration purposes.

## Current Status

- ✅ Backend API updated for Gemini
- ✅ Frontend interface ready
- ✅ Database schema implemented
- ✅ FAQ system integrated
- ⚠️  Waiting for valid Gemini API key

The system is ready to run once you have a valid API key!

