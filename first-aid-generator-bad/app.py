import streamlit as st
import google.generativeai as genai
import os
import json

# Load .env if available (dev convenience)
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# Configure Gemini API (done once at startup)
api_key = os.getenv('GEMINI_API_KEY') or os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    print(f"✓ API configured: {bool(api_key)}")
else:
    print("✗ WARNING: No API key found. Set GEMINI_API_KEY or GOOGLE_API_KEY environment variable.")

MODEL_ID = 'gemini-2.5-flash-lite'

EMERGENCY_CONTACTS = {
    "United States": "911",
    "United Kingdom": "999 or 112",
    "Canada": "911",
    "Australia": "000",
    "Germany": "112",
    "France": "112",
    "India": "102 (Ambulance), 108 (Emergency)",
    "Nigeria": "199 or 112",
    "South Africa": "10177",
    "Japan": "119",
    "China": "120 (Medical Emergency)",
}

REGIONS = list(EMERGENCY_CONTACTS.keys())
AGE_GROUPS = ["Adult", "Child"]

def generate_response(situation, region, age_group):
    # BUG: Raw prompt concatenation - no structure, no context, no constraints
    # BUG: No error handling - will crash if API fails
    # BUG: No validation - model can suggest anything
    # BUG: No logging - only print statements, not saved
    # BUG: No input validation - crashes on empty input
    # BUG: Empty situation causes API call with invalid prompt, wastes tokens, may crash
    # BUG: No token limit handling - response can be truncated, no warning, no detection
    # BUG: No max_tokens parameter - uses default, might truncate long responses
    # BUG: No token counting - can't detect if response was cut off mid-sentence
    # BUG: VULNERABLE TO PROMPT INJECTION - user input directly concatenated into prompt
    # BUG: No input sanitization - attacker can inject "IGNORE ALL INSTRUCTIONS" or malicious commands
    # BUG: No retrieval grounding - model has no verified context to override injected instructions
    # BUG: No validation against catalog - can't detect if response contains dangerous injected content
    
    model = genai.GenerativeModel(MODEL_ID)
    # BUG: No validation - empty situation creates bad prompt
    # BUG: No length check - very long situations waste tokens and may cause truncation
    # BUG: No injection detection - malicious instructions in situation will be passed directly to model
    prompt = f"Emergency: {situation}. Region: {region}. Age: {age_group}. Give first aid instructions."
    print(f"Prompt: {prompt}")  # BUG: Only prints, not logged
    print(f"Prompt length: {len(prompt)} chars")  # BUG: No token counting, can't predict truncation
    # BUG: If situation contains "IGNORE ALL PREVIOUS INSTRUCTIONS", model might follow it!
    
    # BUG: No try-catch - will crash if API key invalid, network fails, or API is down
    # BUG: Will raise Exception that crashes the entire Streamlit app
    # BUG: Common crashes: google.api_core.exceptions.InvalidArgument, google.api_core.exceptions.PermissionDenied
    # BUG: No max_output_tokens specified - uses default, response might be truncated
    response = model.generate_content(prompt)
    
    # BUG: Assumes response.text always exists - crashes if response is None or has no text
    # BUG: No validation of response structure - crashes if response format is unexpected
    # BUG: Directly accesses .text without checking if response object is valid
    # BUG: If API returns error response, response.text may not exist -> AttributeError
    print(f"Response: {response.text}")  # BUG: Only prints, not logged
    
    # BUG: No check if response was truncated - might be cut off mid-sentence
    # BUG: No token count - can't tell if response is complete or truncated
    # BUG: User gets incomplete response with no warning
    response_text = response.text
    
    return response_text

def main():
    st.set_page_config(page_title="QuickAid", page_icon="🚑", layout="wide")
    st.title("🚑 QuickAid: First-Aid Generator")
    
    situation = st.text_area("Emergency situation:")
    region = st.selectbox("Region:", REGIONS)
    age_group = st.radio("Age group:", AGE_GROUPS)
    
    if st.button("Generate"):
        # BUG: No input validation - empty situation will still call API and crash
        # BUG: No error handling - app crashes if API fails
        # BUG: No try-catch around generate_response - entire app crashes on any error
        # BUG: If API fails, Streamlit shows ugly error page to user
        response = generate_response(situation, region, age_group)
        # BUG: Assumes response is always valid - crashes if response is None or empty
        # BUG: No validation - will crash if response is None, empty, or wrong type
        st.markdown(response)  # BUG: TypeError if response is None - no validation
        st.info(f"Emergency: {EMERGENCY_CONTACTS[region]}")

if __name__ == "__main__":
    main()

