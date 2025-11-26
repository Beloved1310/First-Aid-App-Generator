import streamlit as st
import openai
import os
import re
import random
from typing import Dict, Optional

# Emergency contacts by region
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

# Mock first-aid responses database
FIRST_AID_RESPONSES = {
    "bleeding": {
        "adult": """
## 🩺 IMMEDIATE ACTIONS
- **Call emergency services immediately if bleeding is severe**
- Apply direct pressure to the wound with a clean cloth
- Do not remove any embedded objects
- Elevate the injured area above heart level if possible

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Control the bleeding:**
   - Apply firm, direct pressure with a clean cloth or bandage
   - If blood soaks through, add more layers - don't remove the original
   - Maintain pressure for 10-15 minutes without checking

2. **Position the person:**
   - Have them lie down if possible
   - Elevate the bleeding area above the heart if no fracture is suspected
   - Keep the person warm with a blanket

3. **Monitor vital signs:**
   - Watch for signs of shock (pale skin, rapid pulse, weakness)
   - Keep the person conscious and talking
   - Do not give food or water

## 🚨 WHEN TO SEEK HELP
- Bleeding doesn't stop after 15 minutes of direct pressure
- Blood is spurting or flowing heavily
- Signs of shock appear
- Large or deep wounds
- Any doubt about severity

## ⚠️ IMPORTANT WARNINGS
- Never remove embedded objects (glass, knives, etc.)
- Don't use a tourniquet unless trained
- Watch for signs of infection in following days
        """,
        "child": """
## 🩺 IMMEDIATE ACTIONS (CHILD)
- **Call emergency services immediately - children lose blood faster than adults**
- Stay calm - your composure helps the child
- Apply gentle but firm pressure with clean cloth
- Comfort and reassure the child

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Control bleeding gently:**
   - Use lighter pressure than for adults
   - Children's skin is more delicate
   - Use smaller bandages appropriate for child's size
   - Keep pressure consistent for 10-15 minutes

2. **Keep child calm:**
   - Speak in soothing voice
   - Allow parent/guardian to comfort if present
   - Distract with gentle conversation
   - Position comfortably

3. **Monitor closely:**
   - Children can deteriorate quickly
   - Watch for rapid breathing or pale skin
   - Check pulse - normal child rate is 80-120 bpm

## 🚨 WHEN TO SEEK HELP
- Any significant bleeding in children needs medical attention
- Child becomes drowsy or unresponsive
- Bleeding doesn't slow after 10 minutes
- Any signs of shock

## ⚠️ IMPORTANT WARNINGS
- Children lose blood volume faster than adults
- Lower threshold for calling emergency services
- Never leave a bleeding child alone
        """
    },
    "choking": {
        "adult": """
## 🩺 IMMEDIATE ACTIONS
- **Encourage coughing if person can still speak/cough**
- If unable to cough/speak, prepare for Heimlich maneuver
- Call for help immediately
- Stay behind the person

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Assess the situation:**
   - Can they speak, cough, or breathe?
   - If yes, encourage forceful coughing
   - If no, proceed to abdominal thrusts

2. **Heimlich Maneuver:**
   - Stand behind the person
   - Place arms around their waist
   - Make a fist with one hand, place above navel
   - Grasp fist with other hand
   - Give quick upward thrusts
   - Continue until object is expelled or person becomes unconscious

3. **If person becomes unconscious:**
   - Lower to ground carefully
   - Begin CPR starting with chest compressions
   - Check mouth for visible objects before rescue breaths

## 🚨 WHEN TO SEEK HELP
- Call emergency services immediately for complete obstruction
- Even if object is removed, seek medical attention
- Any breathing difficulties persist

## ⚠️ IMPORTANT WARNINGS
- Don't perform blind finger sweeps
- Don't hit the back of someone who is choking while standing
- Pregnant women and obese individuals need chest thrusts instead
        """,
        "child": """
## 🩺 IMMEDIATE ACTIONS (CHILD)
- **For infants under 1 year: Use back blows and chest compressions**
- **For children over 1: Modified Heimlich maneuver**
- Call emergency services immediately
- Stay calm to help the child

## 📋 STEP-BY-STEP INSTRUCTIONS
**For Infants (under 1 year):**
1. Hold baby face down on your forearm
2. Support head and neck with your hand
3. Give 5 back blows between shoulder blades
4. Turn baby over, give 5 chest compressions
5. Repeat until object comes out

**For Children (over 1 year):**
1. Kneel or stand behind child
2. Place arms around waist
3. Use gentler pressure than for adults
4. Fist placement same as adults but gentler
5. Quick upward thrusts until object expelled

## 🚨 WHEN TO SEEK HELP
- Call emergency services immediately
- Any choking in children is serious
- Even if resolved, seek medical evaluation

## ⚠️ IMPORTANT WARNINGS
- Never use full adult force on children
- For infants, never perform abdominal thrusts
- Don't put fingers in mouth unless you can see the object
        """
    },
    "unconscious": {
        "adult": """
## 🩺 IMMEDIATE ACTIONS
- **Check responsiveness by tapping shoulders and shouting**
- **Call emergency services immediately**
- Check for breathing and pulse
- If not breathing normally, begin CPR

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Check responsiveness:**
   - Tap shoulders firmly and shout "Are you okay?"
   - If no response, call for help
   - Check for normal breathing for no more than 10 seconds

2. **Position the person:**
   - If breathing normally: Recovery position (on side)
   - If not breathing: On back on firm surface
   - Tilt head back slightly, lift chin

3. **If not breathing - Start CPR:**
   - Place heel of hand on center of chest
   - Interlock fingers, keep arms straight
   - Push hard and fast 2 inches deep
   - 30 compressions, then 2 rescue breaths
   - Continue until help arrives

## 🚨 WHEN TO SEEK HELP
- Call emergency services immediately for any unconscious person
- Continue CPR until professionals arrive
- Get AED if available

## ⚠️ IMPORTANT WARNINGS
- Don't move person if neck/spine injury suspected
- Don't give food or water
- Don't leave unconscious person alone
        """,
        "child": """
## 🩺 IMMEDIATE ACTIONS (CHILD)
- **Gently tap and call child's name**
- **Call emergency services immediately**
- Check breathing - children breathe faster than adults
- Be prepared to start CPR

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Assess the child:**
   - Gently tap and call their name
   - Look for normal breathing (not gasping)
   - Check pulse at neck or wrist

2. **Recovery position (if breathing):**
   - Place child on side
   - Support head and neck
   - Ensure airway remains open

3. **CPR if not breathing:**
   - Use one or two hands depending on child size
   - Compress 1/3 depth of chest
   - 30 compressions to 2 breaths
   - Rate of 100-120 compressions per minute

## 🚨 WHEN TO SEEK HELP
- Any unconscious child needs immediate emergency care
- Call emergency services first, then begin care
- Continue until help arrives

## ⚠️ IMPORTANT WARNINGS
- Children can deteriorate rapidly
- Use appropriate force for child's size
- Don't assume child is "just sleeping" if unresponsive
        """
    },
    "burn": {
        "adult": """
## 🩺 IMMEDIATE ACTIONS
- **Remove from heat source safely**
- **Cool the burn with cool (not cold) water for 10-20 minutes**
- Remove jewelry/tight clothing before swelling occurs
- Do not apply ice, butter, or home remedies

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Stop the burning process:**
   - Remove from heat source
   - Remove hot or burning clothing (if not stuck)
   - Cool with running water for 10-20 minutes

2. **Assess the burn:**
   - First degree: Red, painful, no blisters
   - Second degree: Red, painful, with blisters
   - Third degree: White/charred, may not be painful

3. **Provide first aid:**
   - Cover with sterile, non-stick bandage
   - Take pain medication if needed
   - Protect from further injury
   - Monitor for signs of infection

## 🚨 WHEN TO SEEK HELP
- Burns larger than palm of hand
- Third-degree burns of any size
- Burns on face, hands, feet, or genitals
- Chemical or electrical burns
- Signs of infection

## ⚠️ IMPORTANT WARNINGS
- Never use ice, butter, or oil
- Don't break blisters
- Watch for signs of shock with large burns
        """,
        "child": """
## 🩺 IMMEDIATE ACTIONS (CHILD)
- **Remove child from danger immediately**
- **Cool burn with lukewarm water for 10-20 minutes**
- Comfort and reassure the child
- Remove clothing/jewelry before swelling

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Safety first:**
   - Remove child from heat source
   - Use lukewarm (not cold) water for cooling
   - Children lose heat faster than adults

2. **Cooling the burn:**
   - Run lukewarm water over burn for 10-15 minutes
   - If child becomes cold, stop cooling and warm them
   - Use gentle stream, not forceful water

3. **Comfort measures:**
   - Keep child calm and warm
   - Cover burn with clean, loose bandage
   - Give age-appropriate pain medication

## 🚨 WHEN TO SEEK HELP
- Any burn larger than child's palm
- Burns on face, hands, feet, or diaper area
- Any burn that looks white or charred
- Child appears to be in severe pain
- Any doubt about severity

## ⚠️ IMPORTANT WARNINGS
- Children have thinner skin - burns can be deeper
- Lower threshold for seeking medical care
- Watch for signs of shock more carefully
        """
    },
    "fracture": {
        "adult": """
## 🩺 IMMEDIATE ACTIONS
- **Do not move the injured person unless in immediate danger**
- Call emergency services for suspected fractures
- Support the injured area
- Check circulation below the injury

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Assess the injury:**
   - Look for deformity, swelling, or obvious breaks
   - Ask about pain and inability to move
   - Check circulation (pulse, warmth, color) below injury

2. **Immobilize the area:**
   - Support above and below the suspected fracture
   - Use splints if trained and available
   - Don't try to realign bones
   - Secure but don't wrap too tightly

3. **Manage pain and shock:**
   - Keep person still and comfortable
   - Cover with blanket to maintain body temperature
   - Monitor vital signs
   - Do not give food or water

## 🚨 WHEN TO SEEK HELP
- All suspected fractures need medical evaluation
- Open fractures (bone visible) need immediate care
- Loss of circulation below injury
- Signs of shock

## ⚠️ IMPORTANT WARNINGS
- Don't move person unless absolutely necessary
- Don't try to push protruding bones back in
- Check circulation frequently
        """,
        "child": """
## 🩺 IMMEDIATE ACTIONS (CHILD)
- **Keep child as still as possible**
- **Comfort and reassure - fear can worsen pain**
- Call emergency services immediately
- Support the injured area gently

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Calm the child:**
   - Speak in soothing voice
   - Don't promise it won't hurt
   - Allow parent/guardian to comfort
   - Keep child still

2. **Support the injury:**
   - Use pillows or blankets for support
   - Don't attempt to straighten limbs
   - Immobilize gently with available materials
   - Check fingers/toes for circulation

3. **Prepare for transport:**
   - Keep child warm
   - Monitor breathing and consciousness
   - Note time of injury

## 🚨 WHEN TO SEEK HELP
- All suspected fractures in children need immediate medical care
- Children's bones heal differently than adults
- Growth plate injuries can affect development

## ⚠️ IMPORTANT WARNINGS
- Children may not be able to describe pain accurately
- Fractures can be less obvious in children
- Priority is keeping child calm and still
        """
    }
}

# Keywords for matching emergency situations
EMERGENCY_KEYWORDS = {
    "bleeding": ["bleeding", "blood", "cut", "wound", "laceration", "hemorrhage", "gash"],
    "choking": ["choking", "choke", "swallowed", "stuck throat", "can't breathe", "object stuck"],
    "unconscious": ["unconscious", "unresponsive", "passed out", "fainted", "not responding", "collapse"],
    "burn": ["burn", "burned", "fire", "hot", "scalded", "chemical burn", "electrical burn"],
    "fracture": ["broken", "fracture", "snap", "bone", "twisted", "can't move", "deformed"]
}

def detect_emergency_type(situation: str) -> str:
    """Detect the type of emergency based on keywords in the situation description."""
    situation_lower = situation.lower()
    
    for emergency_type, keywords in EMERGENCY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in situation_lower:
                return emergency_type
    
    # Default fallback for unrecognized situations
    return "general"

def generate_mock_response(situation: str, region: str, age_group: str) -> str:
    """Generate a realistic first-aid response without using OpenAI API."""
    emergency_type = detect_emergency_type(situation)
    
    # Get the appropriate response from our database
    if emergency_type in FIRST_AID_RESPONSES:
        response_template = FIRST_AID_RESPONSES[emergency_type][age_group.lower()]
        return response_template.strip()
    
    # General fallback response
    return f"""
## 🩺 IMMEDIATE ACTIONS
- **Ensure the scene is safe before approaching**
- **Call emergency services: {EMERGENCY_CONTACTS.get(region, "your local emergency number")}**
- Stay with the person and keep them comfortable
- Monitor their breathing and consciousness

## 📋 STEP-BY-STEP INSTRUCTIONS
1. **Assess the situation:**
   - Check if the person is conscious and responsive
   - Look for obvious injuries or signs of distress
   - Ensure the area is safe for both of you

2. **Provide basic care:**
   - Keep the person calm and reassured
   - Position them comfortably
   - Maintain their body temperature with blankets if available
   - Do not move them unless absolutely necessary

3. **Monitor vital signs:**
   - Check breathing - should be regular and unlabored
   - Check pulse if trained to do so
   - Watch for changes in consciousness level
   - Note any worsening of symptoms

## 🚨 WHEN TO SEEK HELP
- Call emergency services immediately: {EMERGENCY_CONTACTS.get(region, "your local emergency number")}
- Any worsening of the person's condition
- If you're unsure about the severity
- When in doubt, always err on the side of caution

## ⚠️ IMPORTANT WARNINGS
- This is general guidance - specific situations may require different approaches
- Always prioritize calling emergency services for serious situations
- Do not attempt procedures you're not trained for
- Stay with the person until professional help arrives
    """.strip()

def get_openai_client():
    """Initialize OpenAI client - now optional for simulation mode."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    
    try:
        client = openai.OpenAI(api_key=api_key)
        return client
    except Exception as e:
        return None

def construct_prompt(situation: str, region: str, age_group: str) -> str:
    """Construct a prompt for the LLM based on user inputs."""
    prompt = f"""You are a certified first aid expert providing emergency guidance. 

SITUATION: {situation}
REGION: {region}
AGE GROUP: {age_group}

Please provide clear, step-by-step first aid instructions for this emergency situation. Consider the following:

1. The person affected is in the {age_group.lower()} age group
2. This is happening in {region}
3. Prioritize immediate life-saving actions
4. Use simple, clear language that can be understood under stress
5. Include when to call emergency services
6. Mention any age-specific considerations

Format your response with:
- IMMEDIATE ACTIONS (what to do right now)
- STEP-BY-STEP INSTRUCTIONS
- WHEN TO SEEK HELP
- IMPORTANT WARNINGS/NOTES

Remember: This is emergency guidance only. Always call emergency services for serious situations."""

    return prompt

def generate_first_aid_response(client, situation: str, region: str, age_group: str) -> Optional[str]:
    """Generate first aid response - try OpenAI API first, fallback to simulation."""
    # Try OpenAI API if client is available
    if client:
        try:
            prompt = construct_prompt(situation, region, age_group)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a certified first aid expert providing emergency guidance. Always prioritize safety and recommend calling emergency services when appropriate."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            st.warning(f"OpenAI API unavailable ({str(e)}). Using simulation mode.")
    
    # Fallback to simulation mode
    return generate_mock_response(situation, region, age_group)

def main():
    st.set_page_config(
        page_title="QuickAid - First Aid Generator",
        page_icon="🚑",
        layout="wide"
    )
    
    st.title("🚑 QuickAid: First-Aid & Emergency Info Generator")
    st.markdown("Get immediate first-aid guidance for emergency situations.")
    
    # Sidebar for configuration
    st.sidebar.title("Configuration")
    
    # Mode selection
    mode = st.sidebar.radio(
        "Select Mode:",
        ["Simulation Mode (No API Key Required)", "OpenAI API Mode"],
        index=0
    )
    
    client = None
    if mode == "OpenAI API Mode":
        api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")
        if api_key:
            try:
                client = openai.OpenAI(api_key=api_key)
                st.sidebar.success("✅ OpenAI API Connected")
            except Exception as e:
                st.sidebar.error(f"❌ API Error: {str(e)}")
        else:
            st.sidebar.info("💡 Enter API key to use OpenAI mode")
    else:
        st.sidebar.success("✅ Simulation Mode Active")
        st.sidebar.info("💡 Using built-in first-aid knowledge base")
    
    # Main interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("Describe the Emergency Situation")
        situation = st.text_area(
            "What is the emergency situation?",
            height=150,
            placeholder="Describe the emergency situation in detail (e.g., 'Person is unconscious and not breathing', 'Severe cut on arm with heavy bleeding', etc.)"
        )
    
    with col2:
        st.header("Additional Information")
        
        region = st.selectbox(
            "Select your region:",
            REGIONS,
            index=0
        )
        
        age_group = st.radio(
            "Age group of the person affected:",
            AGE_GROUPS,
            index=0
        )
        
        # Display emergency contact for selected region
        st.info(f"🚨 Emergency Contact for {region}: **{EMERGENCY_CONTACTS[region]}**")
    
    # Generate button
    st.markdown("---")
    generate_button = st.button("🚑 Generate First-Aid Guidance", type="primary", use_container_width=True)
    
    # Validation and response generation
    if generate_button:
        if not situation.strip():
            st.error("⚠️ Please describe the emergency situation before generating guidance.")
        else:
            with st.spinner("Generating first-aid guidance..."):
                response = generate_first_aid_response(client, situation, region, age_group)
                
                if response:
                    # Show mode indicator
                    if client:
                        st.success("✅ First-Aid Guidance Generated (OpenAI API)")
                    else:
                        st.success("✅ First-Aid Guidance Generated (Simulation Mode)")
                    
                    # Display response in a nice format
                    st.markdown("## 🩺 Emergency Guidance")
                    st.markdown(response)
                    
                    # Emergency contact reminder
                    st.markdown("---")
                    st.error(f"🚨 **REMEMBER**: For serious emergencies, call {EMERGENCY_CONTACTS[region]} immediately!")
                    
                    # Disclaimer
                    st.markdown("---")
                    if client:
                        st.caption("⚠️ **Disclaimer**: This guidance is generated by AI and is for informational purposes only. Always call emergency services for serious situations.")
                    else:
                        st.caption("⚠️ **Disclaimer**: This guidance is from a built-in knowledge base and is for informational purposes only. Always call emergency services for serious situations.")
                else:
                    st.error("❌ Unable to generate guidance. Please try again.")
    
    # Footer
    st.markdown("---")
    st.markdown("*QuickAid - Providing immediate first-aid guidance when you need it most.*")

if __name__ == "__main__":
    main()