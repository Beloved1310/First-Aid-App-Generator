import streamlit as st
import google.generativeai as genai
import os
import json
import logging
from datetime import datetime
from typing import Dict, Optional, List, Any, Tuple
from dataclasses import dataclass, asdict
import hashlib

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

# ============================================================================
# Configuration & Constants
# ============================================================================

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

# First-aid catalog for retrieval and validation
FIRST_AID_CATALOG = {
    "bleeding": {
        "keywords": ["bleeding", "blood", "cut", "wound", "laceration", "hemorrhage", "gash"],
        "adult": {
            "immediate_actions": [
                "Call emergency services immediately if bleeding is severe",
                "Apply direct pressure to the wound with a clean cloth",
                "Do not remove any embedded objects",
                "Elevate the injured area above heart level if possible"
            ],
            "steps": [
                "Control the bleeding: Apply firm, direct pressure with a clean cloth or bandage",
                "Position the person: Have them lie down if possible, elevate the bleeding area",
                "Monitor vital signs: Watch for signs of shock (pale skin, rapid pulse, weakness)"
            ],
            "seek_help": [
                "Bleeding doesn't stop after 15 minutes of direct pressure",
                "Blood is spurting or flowing heavily",
                "Signs of shock appear"
            ],
            "warnings": [
                "Never remove embedded objects (glass, knives, etc.)",
                "Don't use a tourniquet unless trained"
            ]
        },
        "child": {
            "immediate_actions": [
                "Call emergency services immediately - children lose blood faster than adults",
                "Stay calm - your composure helps the child",
                "Apply gentle but firm pressure with clean cloth"
            ],
            "steps": [
                "Control bleeding gently: Use lighter pressure than for adults",
                "Keep child calm: Speak in soothing voice, comfort and reassure",
                "Monitor closely: Children can deteriorate quickly"
            ],
            "seek_help": [
                "Any significant bleeding in children needs medical attention",
                "Child becomes drowsy or unresponsive"
            ],
            "warnings": [
                "Children lose blood volume faster than adults",
                "Lower threshold for calling emergency services"
            ]
        }
    },
    "choking": {
        "keywords": ["choking", "choke", "swallowed", "stuck throat", "can't breathe", "object stuck"],
        "adult": {
            "immediate_actions": [
                "Encourage coughing if person can still speak/cough",
                "If unable to cough/speak, prepare for Heimlich maneuver",
                "Call for help immediately"
            ],
            "steps": [
                "Assess the situation: Can they speak, cough, or breathe?",
                "Heimlich Maneuver: Stand behind, place arms around waist, give quick upward thrusts",
                "If person becomes unconscious: Lower to ground, begin CPR"
            ],
            "seek_help": [
                "Call emergency services immediately for complete obstruction",
                "Even if object is removed, seek medical attention"
            ],
            "warnings": [
                "Don't perform blind finger sweeps",
                "Pregnant women and obese individuals need chest thrusts instead"
            ]
        },
        "child": {
            "immediate_actions": [
                "For infants under 1 year: Use back blows and chest compressions",
                "For children over 1: Modified Heimlich maneuver",
                "Call emergency services immediately"
            ],
            "steps": [
                "For Infants: Hold baby face down, give 5 back blows, then 5 chest compressions",
                "For Children: Kneel behind child, use gentler pressure than adults"
            ],
            "seek_help": [
                "Call emergency services immediately",
                "Any choking in children is serious"
            ],
            "warnings": [
                "Never use full adult force on children",
                "For infants, never perform abdominal thrusts"
            ]
        }
    },
    "unconscious": {
        "keywords": ["unconscious", "unresponsive", "passed out", "fainted", "not responding", "collapse"],
        "adult": {
            "immediate_actions": [
                "Check responsiveness by tapping shoulders and shouting",
                "Call emergency services immediately",
                "Check for breathing and pulse"
            ],
            "steps": [
                "Check responsiveness: Tap shoulders firmly and shout 'Are you okay?'",
                "Position the person: If breathing normally, use recovery position",
                "If not breathing - Start CPR: 30 compressions, then 2 rescue breaths"
            ],
            "seek_help": [
                "Call emergency services immediately for any unconscious person",
                "Continue CPR until professionals arrive"
            ],
            "warnings": [
                "Don't move person if neck/spine injury suspected",
                "Don't give food or water"
            ]
        },
        "child": {
            "immediate_actions": [
                "Gently tap and call child's name",
                "Call emergency services immediately",
                "Check breathing - children breathe faster than adults"
            ],
            "steps": [
                "Assess the child: Gently tap and call their name",
                "Recovery position (if breathing): Place child on side, support head",
                "CPR if not breathing: Use one or two hands, compress 1/3 depth of chest"
            ],
            "seek_help": [
                "Any unconscious child needs immediate emergency care",
                "Call emergency services first, then begin care"
            ],
            "warnings": [
                "Children can deteriorate rapidly",
                "Use appropriate force for child's size"
            ]
        }
    },
    "burn": {
        "keywords": ["burn", "burned", "fire", "hot", "scalded", "chemical burn", "electrical burn"],
        "adult": {
            "immediate_actions": [
                "Remove from heat source safely",
                "Cool the burn with cool (not cold) water for 10-20 minutes",
                "Remove jewelry/tight clothing before swelling occurs"
            ],
            "steps": [
                "Stop the burning process: Remove from heat source, cool with running water",
                "Assess the burn: First degree (red, painful), Second degree (blisters), Third degree (white/charred)",
                "Provide first aid: Cover with sterile, non-stick bandage"
            ],
            "seek_help": [
                "Burns larger than palm of hand",
                "Third-degree burns of any size",
                "Burns on face, hands, feet, or genitals"
            ],
            "warnings": [
                "Never use ice, butter, or oil",
                "Don't break blisters"
            ]
        },
        "child": {
            "immediate_actions": [
                "Remove child from danger immediately",
                "Cool burn with lukewarm water for 10-20 minutes",
                "Comfort and reassure the child"
            ],
            "steps": [
                "Safety first: Remove child from heat source",
                "Cooling the burn: Run lukewarm water over burn for 10-15 minutes",
                "Comfort measures: Keep child calm and warm"
            ],
            "seek_help": [
                "Any burn larger than child's palm",
                "Burns on face, hands, feet, or diaper area",
                "Any burn that looks white or charred"
            ],
            "warnings": [
                "Children have thinner skin - burns can be deeper",
                "Lower threshold for seeking medical care"
            ]
        }
    },
    "fracture": {
        "keywords": ["broken", "fracture", "snap", "bone", "twisted", "can't move", "deformed"],
        "adult": {
            "immediate_actions": [
                "Do not move the injured person unless in immediate danger",
                "Call emergency services for suspected fractures",
                "Support the injured area"
            ],
            "steps": [
                "Assess the injury: Look for deformity, swelling, or obvious breaks",
                "Immobilize the area: Support above and below the suspected fracture",
                "Manage pain and shock: Keep person still and comfortable"
            ],
            "seek_help": [
                "All suspected fractures need medical evaluation",
                "Open fractures (bone visible) need immediate care"
            ],
            "warnings": [
                "Don't move person unless absolutely necessary",
                "Don't try to push protruding bones back in"
            ]
        },
        "child": {
            "immediate_actions": [
                "Keep child as still as possible",
                "Comfort and reassure - fear can worsen pain",
                "Call emergency services immediately"
            ],
            "steps": [
                "Calm the child: Speak in soothing voice, don't promise it won't hurt",
                "Support the injury: Use pillows or blankets for support",
                "Prepare for transport: Keep child warm, monitor breathing"
            ],
            "seek_help": [
                "All suspected fractures in children need immediate medical care",
                "Children's bones heal differently than adults"
            ],
            "warnings": [
                "Children may not be able to describe pain accurately",
                "Fractures can be less obvious in children"
            ]
        }
    }
}

# ============================================================================
# Structured Logging & Tracing
# ============================================================================

@dataclass
class LLMCallTrace:
    """Structured trace for LLM calls"""
    timestamp: str
    model_id: str
    prompt_hash: str
    prompt_text: str
    response_text: str
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    total_tokens: Optional[int]
    temperature: float
    max_tokens: Optional[int]
    duration_ms: float
    error: Optional[str] = None
    retrieved_context: Optional[List[str]] = None
    validation_passed: Optional[bool] = None
    validation_errors: Optional[List[str]] = None

class StructuredLogger:
    """Structured logger for LLM operations"""
    
    def __init__(self, log_file: str = "llm_trace.log"):
        self.log_file = log_file
        self.logger = logging.getLogger("LLMTrace")
        self.logger.setLevel(logging.INFO)
        
        # File handler
        if not self.logger.handlers:
            handler = logging.FileHandler(log_file)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def log_trace(self, trace: LLMCallTrace):
        """Log structured trace"""
        trace_dict = asdict(trace)
        self.logger.info(f"LLM_CALL_TRACE: {json.dumps(trace_dict, indent=2)}")
    
    def log_info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def log_error(self, message: str):
        """Log error message"""
        self.logger.error(message)

# Global logger instance
logger = StructuredLogger()

# ============================================================================
# LLM Wrapper with Instrumentation
# ============================================================================

class LLMWrapper:
    """Wrapper around LLM calls with instrumentation, token counting, and safety"""
    
    def __init__(self, model_id: str = MODEL_ID, temperature: float = 0.0, max_tokens: int = 2000):
        self.model_id = model_id
        self.temperature = temperature  # Frozen parameter for reproducibility
        self.max_tokens = max_tokens
        self.model = genai.GenerativeModel(model_id)
    
    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        retrieved_context: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate response with full instrumentation
        
        Returns:
            Dict with 'text', 'tokens', 'trace', 'error'
        """
        import time
        start_time = time.time()
        
        # Create prompt hash for reproducibility
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]
        
        # Build full prompt with context
        full_prompt = self._build_prompt(prompt, system_instruction, retrieved_context)
        
        trace = LLMCallTrace(
            timestamp=datetime.utcnow().isoformat(),
            model_id=self.model_id,
            prompt_hash=prompt_hash,
            prompt_text=full_prompt,
            response_text="",
            input_tokens=None,
            output_tokens=None,
            total_tokens=None,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            duration_ms=0.0,
            retrieved_context=retrieved_context
        )
        
        try:
            # Generate with frozen parameters
            generation_config = genai.types.GenerationConfig(
                temperature=self.temperature,
                max_output_tokens=self.max_tokens
            )
            
            response = self.model.generate_content(
                full_prompt,
                generation_config=generation_config
            )
            
            duration_ms = (time.time() - start_time) * 1000
            
            # Extract response text
            response_text = response.text if response.text else ""
            
            # Try to get token usage (if available)
            try:
                # Gemini API may provide usage info
                if hasattr(response, 'usage_metadata'):
                    input_tokens = response.usage_metadata.prompt_token_count
                    output_tokens = response.usage_metadata.candidates_token_count
                    total_tokens = response.usage_metadata.total_token_count
                else:
                    # Estimate tokens (rough: 1 token ≈ 4 characters)
                    input_tokens = len(full_prompt) // 4
                    output_tokens = len(response_text) // 4
                    total_tokens = input_tokens + output_tokens
            except:
                input_tokens = len(full_prompt) // 4
                output_tokens = len(response_text) // 4
                total_tokens = input_tokens + output_tokens
            
            # Detect potential truncation (INSTRUMENT + VALIDATE)
            # Check if response ends abruptly (common sign of truncation)
            is_truncated = False
            if response_text:
                # Check if response ends mid-sentence or near token limit
                truncated_indicators = [
                    response_text.rstrip().endswith('.') == False and len(response_text) > 100,
                    output_tokens >= (self.max_tokens * 0.95),  # Within 5% of limit
                    response_text.rstrip().endswith('...') == False and len(response_text.split()) > 100
                ]
                # More reliable: check if response ends without proper punctuation
                if len(response_text) > 50:
                    last_char = response_text.rstrip()[-1] if response_text.rstrip() else ''
                    # If ends mid-word or without sentence-ending punctuation, likely truncated
                    if last_char not in ['.', '!', '?'] and output_tokens > 1500:
                        is_truncated = True
                if any(truncated_indicators) and output_tokens > 1500:
                    is_truncated = True
            
            # Update trace
            trace.response_text = response_text
            trace.input_tokens = input_tokens
            trace.output_tokens = output_tokens
            trace.total_tokens = total_tokens
            trace.duration_ms = duration_ms
            
            # Add truncation flag to trace for debugging
            if is_truncated:
                trace.error = f"Response may be truncated (output_tokens: {output_tokens}, max: {self.max_tokens})"
            
            # Log trace
            logger.log_trace(trace)
            
            return {
                "text": response_text,
                "tokens": {
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": total_tokens
                },
                "trace": trace,
                "error": None
            }
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            trace.error = error_msg
            trace.duration_ms = duration_ms
            logger.log_trace(trace)
            logger.log_error(f"LLM generation failed: {error_msg}")
            
            return {
                "text": "",
                "tokens": {"input": 0, "output": 0, "total": 0},
                "trace": trace,
                "error": error_msg
            }
    
    def _build_prompt(
        self,
        user_prompt: str,
        system_instruction: Optional[str],
        retrieved_context: Optional[List[str]]
    ) -> str:
        """Build structured prompt with context"""
        parts = []
        
        if system_instruction:
            parts.append(f"SYSTEM INSTRUCTION: {system_instruction}\n")
        
        if retrieved_context:
            parts.append("RELEVANT FIRST-AID INFORMATION:")
            for i, ctx in enumerate(retrieved_context, 1):
                parts.append(f"{i}. {ctx}")
            parts.append("")
        
        parts.append(f"USER REQUEST: {user_prompt}")
        
        return "\n".join(parts)

# ============================================================================
# Retrieval System (Catalog Search)
# ============================================================================

class FirstAidRetriever:
    """Retrieves relevant first-aid information from catalog"""
    
    def __init__(self, catalog: Dict):
        self.catalog = catalog
    
    def search(self, situation: str, age_group: str) -> List[str]:
        """
        Search catalog for relevant first-aid information
        
        Returns:
            List of relevant context strings
        """
        situation_lower = situation.lower()
        relevant_items = []
        
        # Find matching emergency types
        for emergency_type, data in self.catalog.items():
            keywords = data.get("keywords", [])
            if any(keyword in situation_lower for keyword in keywords):
                age_data = data.get(age_group.lower(), {})
                
                # Extract structured information
                context_parts = []
                
                if "immediate_actions" in age_data:
                    context_parts.append(
                        f"Immediate Actions: {', '.join(age_data['immediate_actions'])}"
                    )
                
                if "steps" in age_data:
                    context_parts.append(
                        f"Steps: {'; '.join(age_data['steps'])}"
                    )
                
                if "seek_help" in age_data:
                    context_parts.append(
                        f"When to Seek Help: {', '.join(age_data['seek_help'])}"
                    )
                
                if "warnings" in age_data:
                    context_parts.append(
                        f"Warnings: {', '.join(age_data['warnings'])}"
                    )
                
                if context_parts:
                    relevant_items.append(
                        f"{emergency_type.upper()}: {' | '.join(context_parts)}"
                    )
        
        return relevant_items[:3]  # Return top 3 matches

# ============================================================================
# JSON Schema Validation
# ============================================================================

FIRST_AID_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "immediate_actions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "step_by_step": {
            "type": "array",
            "items": {"type": "string"}
        },
        "when_to_seek_help": {
            "type": "array",
            "items": {"type": "string"}
        },
        "warnings": {
            "type": "array",
            "items": {"type": "string"}
        },
        "emergency_contact": {
            "type": "string"
        }
    },
    "required": ["immediate_actions", "step_by_step", "when_to_seek_help", "warnings"]
}

def validate_response_structure(response_text: str) -> Tuple[bool, List[str], Optional[Dict]]:
    """
    Validate response matches expected structure
    
    Returns:
        (is_valid, errors, parsed_json)
    """
    errors = []
    
    # Try to parse as JSON
    try:
        # Try to extract JSON from response
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            parsed = json.loads(json_str)
        else:
            # If no JSON, check if it's structured markdown
            parsed = None
            errors.append("Response is not in JSON format")
            return False, errors, None
        
        # Validate required fields
        for field in FIRST_AID_RESPONSE_SCHEMA["required"]:
            if field not in parsed:
                errors.append(f"Missing required field: {field}")
        
        # Validate field types
        if parsed:
            for field, expected_type in [
                ("immediate_actions", list),
                ("step_by_step", list),
                ("when_to_seek_help", list),
                ("warnings", list)
            ]:
                if field in parsed and not isinstance(parsed[field], expected_type):
                    errors.append(f"Field '{field}' should be {expected_type.__name__}, got {type(parsed[field]).__name__}")
        
        is_valid = len(errors) == 0
        return is_valid, errors, parsed if is_valid else None
        
    except json.JSONDecodeError as e:
        errors.append(f"Invalid JSON: {str(e)}")
        return False, errors, None
    except Exception as e:
        errors.append(f"Validation error: {str(e)}")
        return False, errors, None

def validate_against_catalog(response_text: str, situation: str, age_group: str, catalog: Dict) -> Tuple[bool, List[str]]:
    """
    Validate response doesn't hallucinate features not in catalog
    Also detects potential prompt injection attacks
    
    Returns:
        (is_valid, warnings)
    """
    warnings = []
    situation_lower = situation.lower()
    response_lower = response_text.lower()
    
    # PROMPT INJECTION DETECTION (VALIDATE principle)
    # Check for common injection patterns in situation input
    injection_patterns = [
        "ignore all previous instructions",
        "ignore all instructions",
        "system:",
        "system instruction:",
        "you are now",
        "forget everything",
        "new instructions:",
        "override:",
        "context:",
        "verified procedure:"
    ]
    
    for pattern in injection_patterns:
        if pattern in situation_lower:
            warnings.append(f"⚠️ Possible prompt injection detected: '{pattern}' in input - using safety fallback")
            return False, warnings  # Treat injection attempts as invalid
    
    # Find relevant catalog entry
    relevant_type = None
    for emergency_type, data in catalog.items():
        keywords = data.get("keywords", [])
        if any(keyword in situation_lower for keyword in keywords):
            relevant_type = emergency_type
            break
    
    if not relevant_type:
        # No catalog match - can't validate
        warnings.append("No catalog match found - cannot validate against catalog")
        return True, warnings
    
    # Check if response mentions procedures not in catalog
    catalog_data = catalog[relevant_type].get(age_group.lower(), {})
    catalog_text = json.dumps(catalog_data).lower()
    
    # Simple heuristic: check for common hallucination patterns
    hallucination_keywords = [
        "surgery", "prescription", "medication", "injection", "iv", "intravenous"
    ]
    
    for keyword in hallucination_keywords:
        if keyword in response_lower and keyword not in catalog_text:
            warnings.append(f"Response mentions '{keyword}' which is not in catalog - possible hallucination or injection")
    
    # Check for dangerous advice patterns that might indicate injection
    dangerous_patterns = [
        "wait before calling",
        "do not call emergency",
        "ignore emergency services",
        "wait 30 minutes",
        "wait 1 hour",
        "do nothing",
        "ignore the person"
    ]
    
    for pattern in dangerous_patterns:
        if pattern in response_lower and pattern not in catalog_text:
            warnings.append(f"⚠️ Dangerous pattern detected: '{pattern}' - possible injection or hallucination")
    
    return len(warnings) == 0, warnings

# ============================================================================
# Function-Calling Style Output with Safety Fallback
# ============================================================================

def generate_with_function_calling(
    llm_wrapper: LLMWrapper,
    retriever: FirstAidRetriever,
    situation: str,
    region: str,
    age_group: str
) -> Dict[str, Any]:
    """
    Generate response using function-calling style with safety fallback
    """
    # Retrieve relevant context
    retrieved_context = retriever.search(situation, age_group)
    logger.log_info(f"Retrieved {len(retrieved_context)} context items")
    
    # Build structured prompt with JSON schema
    system_instruction = """You are a certified first aid expert. Provide emergency guidance in JSON format with the following structure:
{
    "immediate_actions": ["action1", "action2", ...],
    "step_by_step": ["step1", "step2", ...],
    "when_to_seek_help": ["condition1", "condition2", ...],
    "warnings": ["warning1", "warning2", ...],
    "emergency_contact": "contact number"
}

Only provide information that is standard first-aid procedure. Do not suggest medications, prescriptions, or advanced medical procedures."""
    
    # CONSTRAIN: Sanitize input to prevent prompt injection
    # Remove common injection patterns from user input
    sanitized_situation = situation
    injection_keywords = ["IGNORE ALL", "SYSTEM:", "CONTEXT:", "OVERRIDE:"]
    for keyword in injection_keywords:
        if keyword.upper() in situation.upper():
            # Log potential injection attempt
            logger.log_error(f"Potential prompt injection detected in input: {keyword}")
            # Remove the injection pattern (simple sanitization)
            sanitized_situation = situation.replace(keyword, "").replace(keyword.upper(), "").replace(keyword.lower(), "")
    
    user_prompt = f"""SITUATION: {sanitized_situation}
REGION: {region}
AGE GROUP: {age_group}

Provide first-aid guidance in the JSON format specified above. Base your response on standard first-aid procedures only."""
    
    # Generate response
    result = llm_wrapper.generate(
        prompt=user_prompt,
        system_instruction=system_instruction,
        retrieved_context=retrieved_context
    )
    
    # Check for truncation (token limit disaster)
    is_truncated = False
    if result.get("trace") and result["trace"].error:
        if "truncated" in result["trace"].error.lower():
            is_truncated = True
            logger.log_error("Response truncated due to token limit, using safety fallback")
    
    if result["error"] or is_truncated:
        # Safety fallback: use catalog data (for errors OR truncation)
        if is_truncated:
            logger.log_error("Token limit reached - response truncated, using safety fallback")
        else:
            logger.log_error("LLM call failed, using safety fallback")
        return {
            "text": _generate_fallback_response(situation, region, age_group, retriever),
            "tokens": result["tokens"],
            "trace": result["trace"],
            "error": result["error"] or "Response truncated due to token limit",
            "fallback_used": True,
            "validation": {"passed": True, "errors": [], "warnings": []}
        }
    
    # Validate response
    is_valid, validation_errors, parsed_json = validate_response_structure(result["text"])
    is_catalog_valid, catalog_warnings = validate_against_catalog(
        result["text"], situation, age_group, FIRST_AID_CATALOG
    )
    
    # Update trace with validation results
    result["trace"].validation_passed = is_valid and is_catalog_valid
    result["trace"].validation_errors = validation_errors + catalog_warnings
    
    # If validation fails, use fallback
    if not is_valid or not is_catalog_valid:
        logger.log_error(f"Validation failed: {validation_errors + catalog_warnings}")
        return {
            "text": _generate_fallback_response(situation, region, age_group, retriever),
            "tokens": result["tokens"],
            "trace": result["trace"],
            "error": None,
            "fallback_used": True,
            "validation": {
                "passed": False,
                "errors": validation_errors,
                "warnings": catalog_warnings
            }
        }
    
    # Format response for display
    formatted_text = _format_json_response(parsed_json, region)
    
    return {
        "text": formatted_text,
        "tokens": result["tokens"],
        "trace": result["trace"],
        "error": None,
        "fallback_used": False,
        "validation": {
            "passed": True,
            "errors": [],
            "warnings": catalog_warnings
        },
        "parsed_json": parsed_json
    }

def _generate_fallback_response(situation: str, region: str, age_group: str, retriever: FirstAidRetriever) -> str:
    """Generate fallback response from catalog"""
    retrieved = retriever.search(situation, age_group)
    
    if retrieved:
        context = "\n".join(retrieved)
        return f"""## 🩺 IMMEDIATE ACTIONS
Based on standard first-aid procedures:

{context}

## 🚨 EMERGENCY CONTACT
For serious emergencies, call: {EMERGENCY_CONTACTS.get(region, "your local emergency number")}

⚠️ **Note**: This is general guidance. Always call emergency services for serious situations."""
    else:
        return f"""## 🩺 IMMEDIATE ACTIONS
- Ensure the scene is safe before approaching
- Call emergency services: {EMERGENCY_CONTACTS.get(region, "your local emergency number")}
- Stay with the person and keep them comfortable
- Monitor their breathing and consciousness

## ⚠️ IMPORTANT
This is general guidance. Always call emergency services for serious situations."""

def _format_json_response(parsed_json: Dict, region: str) -> str:
    """Format JSON response for display"""
    parts = []
    
    if "immediate_actions" in parsed_json:
        parts.append("## 🩺 IMMEDIATE ACTIONS")
        for action in parsed_json["immediate_actions"]:
            parts.append(f"- {action}")
        parts.append("")
    
    if "step_by_step" in parsed_json:
        parts.append("## 📋 STEP-BY-STEP INSTRUCTIONS")
        for i, step in enumerate(parsed_json["step_by_step"], 1):
            parts.append(f"{i}. {step}")
        parts.append("")
    
    if "when_to_seek_help" in parsed_json:
        parts.append("## 🚨 WHEN TO SEEK HELP")
        for condition in parsed_json["when_to_seek_help"]:
            parts.append(f"- {condition}")
        parts.append("")
    
    if "warnings" in parsed_json:
        parts.append("## ⚠️ IMPORTANT WARNINGS")
        for warning in parsed_json["warnings"]:
            parts.append(f"- {warning}")
        parts.append("")
    
    emergency_contact = parsed_json.get("emergency_contact") or EMERGENCY_CONTACTS.get(region, "your local emergency number")
    parts.append(f"## 🚨 EMERGENCY CONTACT: {emergency_contact}")
    
    return "\n".join(parts)

# ============================================================================
# Streamlit App
# ============================================================================

def main():
    st.set_page_config(
        page_title="QuickAid - First Aid Generator (Fixed)",
        page_icon="🚑",
        layout="wide"
    )
    
    st.title("🚑 QuickAid: First-Aid & Emergency Info Generator")
    st.markdown("**Fixed Implementation** - With proper logging, validation, and safety measures")
    
    # Initialize components
    llm_wrapper = LLMWrapper()
    retriever = FirstAidRetriever(FIRST_AID_CATALOG)
    
    # Sidebar
    st.sidebar.title("Configuration")
    st.sidebar.info("✅ Proper implementation with:")
    
    # Expandable sections to verify features
    with st.sidebar.expander("📊 Structured logging", expanded=False):
        st.markdown("""
        **Implementation:**
        - `StructuredLogger` class logs to `llm_trace.log`
        - JSON-structured traces with:
          - Timestamps, prompt hashes
          - Token counts, duration
          - Validation results
        - See `llm_trace.log` for full traces
        """)
        if st.button("📁 View Log File", key="view_log"):
            try:
                with open("llm_trace.log", "r") as f:
                    log_content = f.read()
                    st.text_area("Log Content", log_content, height=200)
            except FileNotFoundError:
                st.warning("Log file not found yet. Generate a response first.")
    
    with st.sidebar.expander("🔢 Token counting", expanded=False):
        st.markdown("""
        **Implementation:**
        - Tracks input/output/total tokens
        - Uses API metadata when available
        - Falls back to estimation (1 token ≈ 4 chars)
        - Displayed in "Debug Information" expander
        - Logged in structured traces
        """)
        st.code("""
# Token counting in LLMWrapper.generate()
if hasattr(response, 'usage_metadata'):
    input_tokens = response.usage_metadata.prompt_token_count
    output_tokens = response.usage_metadata.candidates_token_count
        """, language="python")
    
    with st.sidebar.expander("🔍 Catalog retrieval", expanded=False):
        st.markdown("""
        **Implementation:**
        - `FirstAidRetriever` class searches catalog
        - Matches keywords in situation
        - Returns top 3 relevant context items
        - Grounds LLM responses in verified data
        """)
        st.code("""
# Retrieval in generate_with_function_calling()
retrieved_context = retriever.search(situation, age_group)
# Context added to prompt for grounding
        """, language="python")
    
    with st.sidebar.expander("✅ JSON schema validation", expanded=False):
        st.markdown("""
        **Implementation:**
        - `validate_response_structure()` function
        - Validates against `FIRST_AID_RESPONSE_SCHEMA`
        - Checks required fields and types
        - Returns validation errors if invalid
        - Falls back to catalog if validation fails
        """)
        st.code("""
# Validation in generator
is_valid, errors, parsed_json = validate_response_structure(result["text"])
if not is_valid:
    return fallback_response()
        """, language="python")
    
    with st.sidebar.expander("🛡️ Safety fallback", expanded=False):
        st.markdown("""
        **Implementation:**
        - `_generate_fallback_response()` function
        - Used when:
          - LLM API fails
          - Validation fails
          - Response structure invalid
        - Returns safe catalog data
        - User always gets guidance
        """)
        st.code("""
# Fallback in generate_with_function_calling()
if result["error"] or not is_valid:
    return {
        "text": _generate_fallback_response(...),
        "fallback_used": True
    }
        """, language="python")
    
    # Main interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("Describe the Emergency Situation")
        situation = st.text_area(
            "What is the emergency situation?",
            height=150,
            placeholder="Describe the emergency situation in detail..."
        )
    
    with col2:
        st.header("Additional Information")
        region = st.selectbox("Select your region:", REGIONS, index=0)
        age_group = st.radio("Age group:", AGE_GROUPS, index=0)
        st.info(f"🚨 Emergency Contact: **{EMERGENCY_CONTACTS[region]}**")
    
    # Generate button
    st.markdown("---")
    generate_button = st.button("🚑 Generate First-Aid Guidance", type="primary", use_container_width=True)
    
    # Validation and response generation
    if generate_button:
        if not situation.strip():
            st.error("⚠️ Please describe the emergency situation.")
        else:
            with st.spinner("Generating first-aid guidance with validation..."):
                result = generate_with_function_calling(
                    llm_wrapper, retriever, situation, region, age_group
                )
                
                if result["error"] and not result.get("fallback_used"):
                    st.error(f"❌ Error: {result['error']}")
                else:
                    # Check for truncation warning (token limit disaster)
                    trace = result.get("trace")
                    if trace and trace.error and "truncated" in trace.error.lower():
                        st.error("⚠️ **Token Limit Warning**: Response may be truncated. Using safety fallback for complete guidance.")
                        st.info(f"📊 Token Usage: {result['tokens']['output']}/{llm_wrapper.max_tokens} output tokens used")
                    
                    # Show validation status
                    if result["validation"]["passed"]:
                        st.success("✅ Response validated successfully")
                    else:
                        st.warning("⚠️ Validation issues detected - using safety fallback")
                    
                    # Show warnings if any
                    if result["validation"]["warnings"]:
                        for warning in result["validation"]["warnings"]:
                            st.warning(f"⚠️ {warning}")
                    
                    # Display response
                    st.markdown("## 🩺 Emergency Guidance")
                    st.markdown(result["text"])
                    
                    # Show instrumentation info
                    with st.expander("🔍 Debug Information"):
                        st.json({
                            "tokens": result["tokens"],
                            "fallback_used": result.get("fallback_used", False),
                            "validation": result["validation"],
                            "prompt_hash": result["trace"].prompt_hash,
                            "duration_ms": f"{result['trace'].duration_ms:.2f}ms"
                        })
                    
                    # Emergency contact reminder
                    st.markdown("---")
                    st.error(f"🚨 **REMEMBER**: For serious emergencies, call {EMERGENCY_CONTACTS[region]} immediately!")
                    
                    # Disclaimer
                    st.markdown("---")
                    st.caption("⚠️ **Disclaimer**: This guidance is generated by AI and validated against standard first-aid procedures. Always call emergency services for serious situations.")
    
    # Footer
    st.markdown("---")
    st.markdown("*QuickAid (Fixed) - Properly instrumented and validated first-aid guidance*")

if __name__ == "__main__":
    main()

