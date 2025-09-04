import os
import requests
import google.generativeai as genai
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv
from backend.utils import estimate_volume


# Load environment variables from .env file
load_dotenv()


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
USDA_API_KEY = os.getenv("USDA_API_KEY")

if not GEMINI_API_KEY or not USDA_API_KEY:
    raise ValueError("Missing API keys. Check your .env file.")

genai.configure(api_key=GEMINI_API_KEY)


app = FastAPI()

# Enable CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class FoodRequest(BaseModel):
    food_name: str


def fetch_usda_calories(food_name: str):
    """Fetch calorie data from USDA FoodData Central API safely."""
    url = f"https://api.nal.usda.gov/fdc/v1/foods/search?query={food_name}&api_key={USDA_API_KEY}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        if "foods" in data and len(data["foods"]) > 0:
            food_nutrients = data["foods"][0].get("foodNutrients", [])
            for nutrient in food_nutrients:
                if nutrient.get("nutrientName") == "Energy" and nutrient.get("unitName") == "KCAL":
                    return nutrient.get("value", "N/A")
    except requests.exceptions.RequestException as e:
        print(f"Error calling USDA API: {e}")
        return "API Error"
    
    return "N/A"

@app.post("/estimate-calories-text/")
async def estimate_calories_text(data: FoodRequest):
    """Get calories using Gemini + USDA API"""
    usda_calories = fetch_usda_calories(data.food_name)
    
    prompt = (
        "You are a helpful nutrition assistant. "
        f"Based on USDA data that lists {data.food_name} at roughly {usda_calories} kcal per 100g, "
        "provide a concise calorie estimate for a typical single serving. "
        "Respond with only a calorie range and a short description. "
        "Example: 'A typical serving of Masala Dosa (1 piece) contains 300-400 kcal.'"
    )
    
    # --- CHANGE: Updated to the faster, more modern Flash model ---
    model = genai.GenerativeModel("gemini-1.5-flash-latest")
    response = model.generate_content(prompt)
    
    return {
        "food": data.food_name,
        "usda_calories_per_100g": usda_calories,
        "gemini_estimate_for_serving": response.text.strip()
    }

@app.post("/estimate-calories-image/")
async def estimate_calories_image(file: UploadFile = File(...)):
    """Estimate calories from an uploaded food image using Gemini Vision + Volume Estimation"""
    contents = await file.read()
    img = Image.open(BytesIO(contents))
    img_path = f"temp_{file.filename}"
    img.save(img_path)

    try:
        # --- CHANGE: Updated to the recommended Flash model for speed and cost ---
        model = genai.GenerativeModel("gemini-1.5-flash-latest")
        
        prompt_parts = [
            "First, identify the food in the image. Second, estimate the total calories for the portion size shown. "
            "Your entire response must be in the format: 'Food Name, XXX-YYY kcal'. "
            "Do not add any other words or explanation. For example: 'Chicken Biryani, 450-550 kcal'.",
            img
        ]
        
        response = model.generate_content(prompt_parts)
        volume = estimate_volume(img_path) # Your volume logic

        return {
            "gemini_vision_response": response.text.strip(),
            "estimated_volume_cm3": volume
        }
    finally:
        # This code will run whether the API call succeeds or fails
        if os.path.exists(img_path):
            os.remove(img_path)