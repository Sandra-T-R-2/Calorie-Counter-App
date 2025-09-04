import os
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Load the .env file
load_dotenv()

# 2. Get the API key from the environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# 3. Configure the genai library with your key
genai.configure(api_key=GEMINI_API_KEY)


# Now the rest of your script will work
print("Available Models:")
try:
    for m in genai.list_models():
        # Check if the model supports content generation
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"An error occurred: {e}")
    print("Please ensure your GEMINI_API_KEY in the .env file is correct and has access.")