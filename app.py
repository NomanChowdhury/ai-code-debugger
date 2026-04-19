import os
import re
import streamlit as st
from dotenv import load_dotenv
from PIL import Image
from google import genai

# -------------------------
# Page Config
# -------------------------
st.set_page_config(
    page_title="AI Code Debugger",
    page_icon="🐞",
    layout="centered"
)

# -------------------------
# Load API Key
# -------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY not found. Please add it to your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# -------------------------
# App UI
# -------------------------
st.title("🐞 AI Code Debugger")
st.write("Upload a screenshot of your code error and let AI help you debug it.")

uploaded_file = st.file_uploader(
    "Upload error screenshot",
    type=["png", "jpg", "jpeg"]
)

debug_type = st.selectbox(
    "Choose Output Type",
    ["Select one", "Hints", "Solution with code"]
)

# -------------------------
# Helper Functions
# -------------------------
def detect_language(text: str) -> str:
    text = text.lower()

    patterns = {
        "Python": [r"\bdef\b", r"\bprint\(", r"syntaxerror", r"indentationerror", r"traceback"],
        "JavaScript": [r"\bfunction\b", r"\bconsole\.log\b", r"referenceerror", r"unexpected token"],
        "Java": [r"\bpublic static void main\b", r"cannot find symbol", r"class"],
        "C": [r"#include", r"\bprintf\(", r"expected ';'"],
        "C++": [r"#include", r"\bcout\b", r"\bcin\b"],
        "PHP": [r"<\?php", r"\becho\b", r"parse error"],
    }

    for language, regex_list in patterns.items():
        for pattern in regex_list:
            if re.search(pattern, text):
                return language

    return "Could not confidently detect"


def analyze_error(image, response_type):
    if response_type == "Hints":
        prompt = """
You are an expert software debugger.

Analyze the uploaded screenshot and do the following:
- Identify the programming language
- Explain the error in simple language
- Give only hints and debugging guidance
- Do NOT provide the full corrected code
- Format the response nicely in markdown
- Keep the answer beginner-friendly
"""
    else:
        prompt = """
You are an expert software debugger.

Analyze the uploaded screenshot and do the following:
- Identify the programming language
- Explain the error clearly
- Provide the corrected solution
- Put corrected code inside proper markdown code blocks
- Format the response nicely with headings and bullet points
- Keep the answer beginner-friendly
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, image]
    )

    return response.text


# -------------------------
# Main Action Button
# -------------------------
if st.button("Debug Code"):

    if uploaded_file is None and debug_type == "Select one":
        st.error("Please upload an image and select an output type before clicking Debug Code.")
    elif uploaded_file is None:
        st.error("Please upload an image before clicking Debug Code.")
    elif debug_type == "Select one":
        st.error("Please select an output type before clicking Debug Code.")
    else:
        try:
            image = Image.open(uploaded_file)

            st.image(image, caption="Uploaded Screenshot", use_container_width=True)

            with st.spinner("Analyzing your screenshot... 🔍"):
                result = analyze_error(image, debug_type)

            detected_language = detect_language(result)

            st.success("Analysis complete!")
            st.info(f"Detected Language: {detected_language}")

            st.markdown("## 🧾 Debug Result")
            st.markdown(result)

        except Exception as e:
            st.error(f"Something went wrong: {e}")