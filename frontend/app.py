import streamlit as st
import requests

API_TEXT = "http://127.0.0.1:8000/estimate-calories-text/"
API_IMAGE = "http://127.0.0.1:8000/estimate-calories-image/"

st.set_page_config(page_title="Food Calorie Estimator", layout="wide")
st.title("AI-Powered Food Calorie & Volume Estimator")

tab1, tab2, tab3 = st.tabs([" Text Input", "Image Upload", " Volume Estimation"])

# ------------------- TAB 1 -------------------
with tab1:
    st.subheader("Estimate Calories from Food Name")
    food_name = st.text_input("Enter Food Name")
    if st.button("Estimate from Text"):
        if food_name:
            try:
                response = requests.post(API_TEXT, json={"food_name": food_name})
                if response.status_code == 200:
                    result = response.json()
                    # --- CHANGE: Use the correct key from the backend API ---
                    st.success(f"Estimate: {result['gemini_estimate_for_serving']}")
                    # --- CHANGE: Use the correct key from the backend API ---
                    st.info(f"USDA Reference Calories: {result['usda_calories_per_100g']} kcal/100g")
                else:
                    st.error(f"Error from API: {response.status_code}")
            except requests.exceptions.RequestException as e:
                st.error(f"Could not connect to the backend API. Is it running? Error: {e}")

# ------------------- TAB 2 -------------------
with tab2:
    st.subheader("Estimate Calories from Image")
    image = st.file_uploader("Upload a food image", type=["jpg", "png", "jpeg"])
    if image:
        st.image(image, caption="Uploaded Image")
    
    if st.button("Estimate from Image"):
        if image:
            files = {"file": (image.name, image.getvalue(), image.type)}
            try:
                response = requests.post(API_IMAGE, files=files)
                if response.status_code == 200:
                    result = response.json()
                    # --- CHANGE: Use the correct key from the backend API ---
                    st.success(f"Estimate: {result['gemini_vision_response']}")
                    # --- CHANGE: Use the correct key from the backend API ---
                    st.info(f"Estimated Volume: {result['estimated_volume_cm3']} cm³")
                else:
                    st.error(f"Error from API: {response.status_code}")
            except requests.exceptions.RequestException as e:
                st.error(f"Could not connect to the backend API. Is it running? Error: {e}")


# ------------------- TAB 3 -------------------
with tab3:
    st.markdown("### How Volume Estimation Works")
    st.write(
        "Volume is estimated using computer vision techniques to analyze the food's shape and size from the image. "
        "The model identifies the food item and then calculates its approximate volume in cubic centimeters (cm³). "
        "For more accuracy, a depth-sensing camera or multiple images from different angles could be integrated in a more advanced version."
    )