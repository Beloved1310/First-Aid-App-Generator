# QuickAid: First-Aid & Emergency Info Generator

A Streamlit application that provides immediate first-aid guidance for emergency situations using AI-powered responses.

## Features

- 🚑 Emergency situation input with natural language processing
- 🌍 Region-specific emergency contact information
- 👶👨 Age-appropriate guidance (Child/Adult)
- 🤖 AI-powered first-aid instructions via GEMINI_API
- ✅ Input validation and error handling
- 📱 Mobile-responsive interface

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up your GEMINI_API key:
   - Copy `.env.example` to `.env`
   - Add your GEMINI_API_KEY API key to the `.env` file
   - Or enter it directly in the app's sidebar

## Usage

1. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

2. Open your browser to the provided URL (usually http://localhost:8501)

3. Enter your emergency situation, select your region and age group

4. Click "Generate First-Aid Guidance" to get AI-powered emergency instructions

## Supported Regions

- United States (911)
- United Kingdom (999 or 112)
- Canada (911)
- Australia (000)
- Germany (112)
- France (112)
- India (102/108)
- Nigeria (199/112)
- South Africa (10177)
- Japan (119)
- China (120)

## Important Disclaimer

⚠️ This application provides guidance for informational purposes only and should not replace professional medical advice. Always call emergency services for serious situations.

## Requirements

- Python 3.7+
- GEMINI_API key
- Internet connection