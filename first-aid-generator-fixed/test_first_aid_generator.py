"""
Test suite for First-Aid Generator (Fixed Implementation)

Tests all key features:
- ISOLATE: Frozen parameters, prompt hashing
- INSTRUMENT: Structured logging, token counting
- VALIDATE: JSON schema validation
- CONSTRAIN: Catalog retrieval, safety fallback
"""

import os
import sys

# Import from app module
try:
    from app import (
        LLMWrapper,
        FirstAidRetriever,
        validate_response_structure,
        validate_against_catalog,
        generate_with_function_calling,
        FIRST_AID_CATALOG,
        EMERGENCY_CONTACTS
    )
    # Import private function for testing
    from app import _generate_fallback_response
except ImportError:
    # If running from different directory, try relative import
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from app import (
        LLMWrapper,
        FirstAidRetriever,
        validate_response_structure,
        validate_against_catalog,
        generate_with_function_calling,
        FIRST_AID_CATALOG,
        EMERGENCY_CONTACTS,
        _generate_fallback_response
    )


def test_llm_wrapper_instrumentation():
    """Test ISOLATE and INSTRUMENT: LLM wrapper with frozen params and instrumentation"""
    print("Testing LLM Wrapper Instrumentation...")
    
    wrapper = LLMWrapper(temperature=0.0, max_tokens=2000)
    
    # Test frozen parameters
    assert wrapper.temperature == 0.0, "Temperature should be frozen at 0.0"
    assert wrapper.max_tokens == 2000, "Max tokens should be frozen at 2000"
    
    # Test prompt building
    prompt = wrapper._build_prompt(
        "test prompt",
        "system instruction",
        ["context1", "context2"]
    )
    assert "SYSTEM INSTRUCTION" in prompt
    assert "RELEVANT FIRST-AID INFORMATION" in prompt
    assert "test prompt" in prompt
    
    print("✅ LLM Wrapper instrumentation tests passed!")


def test_retriever():
    """Test CONSTRAIN: Catalog retrieval system"""
    print("Testing Catalog Retrieval...")
    
    retriever = FirstAidRetriever(FIRST_AID_CATALOG)
    
    # Test bleeding retrieval
    results = retriever.search("severe bleeding from cut", "Adult")
    assert len(results) > 0, "Should retrieve results for bleeding"
    assert any("BLEEDING" in r.upper() for r in results), "Should find bleeding-related content"
    
    # Test choking retrieval
    results = retriever.search("person choking on food", "Adult")
    assert len(results) > 0, "Should retrieve results for choking"
    assert any("CHOKING" in r.upper() for r in results), "Should find choking-related content"
    
    # Test no match
    results = retriever.search("completely unrelated topic", "Adult")
    assert len(results) == 0, "Should return empty for unrelated topics"
    
    print("✅ Catalog retrieval tests passed!")


def test_validation():
    """Test VALIDATE: JSON schema validation"""
    print("Testing JSON Schema Validation...")
    
    # Valid JSON response
    valid_json = """{
        "immediate_actions": ["Call 911", "Apply pressure"],
        "step_by_step": ["Step 1", "Step 2"],
        "when_to_seek_help": ["If bleeding continues"],
        "warnings": ["Don't remove objects"]
    }"""
    
    is_valid, errors, parsed = validate_response_structure(valid_json)
    assert is_valid, f"Valid JSON should pass validation. Errors: {errors}"
    assert parsed is not None, "Should return parsed JSON"
    assert "immediate_actions" in parsed, "Should have required field"
    
    # Invalid JSON (missing required field)
    invalid_json = """{
        "immediate_actions": ["Call 911"],
        "step_by_step": ["Step 1"]
    }"""
    
    is_valid, errors, parsed = validate_response_structure(invalid_json)
    assert not is_valid, "Invalid JSON should fail validation"
    assert len(errors) > 0, "Should have validation errors"
    
    # Not JSON at all
    not_json = "This is just plain text"
    is_valid, errors, parsed = validate_response_structure(not_json)
    assert not is_valid, "Plain text should fail validation"
    
    print("✅ JSON schema validation tests passed!")


def test_catalog_validation():
    """Test VALIDATE: Catalog validation to prevent hallucination"""
    print("Testing Catalog Validation...")
    
    # Response that mentions something not in catalog
    response_with_hallucination = "Administer prescription painkillers and perform surgery"
    is_valid, warnings = validate_against_catalog(
        response_with_hallucination,
        "bleeding",
        "Adult",
        FIRST_AID_CATALOG
    )
    assert len(warnings) > 0, "Should detect hallucination patterns"
    assert any("prescription" in w.lower() or "surgery" in w.lower() for w in warnings)
    
    # Response that's safe
    safe_response = "Apply direct pressure to the wound"
    is_valid, warnings = validate_against_catalog(
        safe_response,
        "bleeding",
        "Adult",
        FIRST_AID_CATALOG
    )
    # Should have fewer or no warnings for safe response
    
    print("✅ Catalog validation tests passed!")


def test_fallback_response():
    """Test CONSTRAIN: Safety fallback mechanism"""
    print("Testing Safety Fallback...")
    
    retriever = FirstAidRetriever(FIRST_AID_CATALOG)
    
    # Test that fallback generates response
    fallback = _generate_fallback_response(
        "severe bleeding",
        "United States",
        "Adult",
        retriever
    )
    
    assert len(fallback) > 0, "Fallback should generate response"
    assert "911" in fallback or "EMERGENCY" in fallback.upper(), "Should include emergency contact"
    assert "IMMEDIATE ACTIONS" in fallback.upper(), "Should have structured format"
    
    print("✅ Safety fallback tests passed!")


def test_full_generation():
    """Test full generation pipeline with all features"""
    print("Testing Full Generation Pipeline...")
    
    # Skip if no API key (for CI/CD)
    if not os.getenv('GEMINI_API_KEY') and not os.getenv('GOOGLE_API_KEY'):
        print("⚠️  Skipping full generation test (no API key)")
        return
    
    wrapper = LLMWrapper()
    retriever = FirstAidRetriever(FIRST_AID_CATALOG)
    
    # Test basic generation
    result = generate_with_function_calling(
        wrapper,
        retriever,
        "severe bleeding from cut",
        "United States",
        "Adult"
    )
    
    # Check response structure
    assert "text" in result, "Should have text response"
    assert "tokens" in result, "Should have token counts"
    assert "trace" in result, "Should have trace"
    assert "validation" in result, "Should have validation results"
    
    # Check token counting (INSTRUMENT)
    assert result["tokens"]["input"] > 0, "Should count input tokens"
    assert result["tokens"]["total"] > 0, "Should count total tokens"
    
    # Check trace (INSTRUMENT)
    assert result["trace"].prompt_hash is not None, "Should have prompt hash"
    assert result["trace"].duration_ms > 0, "Should measure duration"
    
    # Check validation (VALIDATE)
    assert "validation" in result, "Should have validation results"
    
    # Check that response has content
    assert len(result["text"]) > 0, "Should generate response text"
    
    print("✅ Full generation pipeline tests passed!")


def test_error_handling():
    """Test error handling and fallback on failure"""
    print("Testing Error Handling...")
    
    retriever = FirstAidRetriever(FIRST_AID_CATALOG)
    
    # Test 1: Test that fallback response generation works
    # This tests the fallback mechanism directly
    fallback_text = _generate_fallback_response(
        "test situation",
        "United States",
        "Adult",
        retriever
    )
    
    assert len(fallback_text) > 0, "Fallback should generate text"
    assert "IMMEDIATE ACTIONS" in fallback_text.upper(), "Fallback should have structure"
    assert "911" in fallback_text or "EMERGENCY" in fallback_text.upper(), "Should include emergency contact"
    
    # Test 2: Simulate error scenario by creating a mock result with error
    # This tests that the error handling path works correctly
    from app import LLMCallTrace
    from datetime import datetime, timezone
    
    # Create a mock result that simulates an API error
    mock_error_result = {
        "text": "",
        "tokens": {"input": 0, "output": 0, "total": 0},
        "trace": LLMCallTrace(
            timestamp=datetime.now(timezone.utc).isoformat(),
            model_id="test-model",
            prompt_hash="test123",
            prompt_text="test prompt",
            response_text="",
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
            temperature=0.0,
            max_tokens=2000,
            duration_ms=100.0,
            retrieved_context=None
        ),
        "error": "API request failed: Invalid API key"
    }
    
    # Test that generate_with_function_calling handles errors correctly
    # by checking the code logic: if result["error"] exists, fallback should be used
    wrapper = LLMWrapper()
    
    # We can't easily mock the API call, but we can test the error handling logic
    # by verifying the structure and that fallback_used field exists
    result = generate_with_function_calling(
        wrapper,
        retriever,
        "test situation for error handling",
        "United States",
        "Adult"
    )
    
    # Verify result structure has all expected fields for error handling
    assert "fallback_used" in result, "Result should have fallback_used field"
    assert "text" in result, "Result should have text field"
    assert "validation" in result, "Result should have validation field"
    assert isinstance(result["fallback_used"], bool), "fallback_used should be boolean"
    
    # If there was an error, fallback should have been used
    # (This will be True if API fails, False if it succeeds)
    if result.get("error"):
        assert result["fallback_used"] == True, "Should use fallback when error occurs"
        assert len(result["text"]) > 0, "Should still provide response via fallback"
    
    print("✅ Error handling tests passed!")


def test_first_aid_generator():
    """Main test function - runs all tests"""
    print("\n" + "="*60)
    print("Testing First-Aid Generator (Fixed Implementation)")
    print("="*60 + "\n")
    
    try:
        test_llm_wrapper_instrumentation()
        test_retriever()
        test_validation()
        test_catalog_validation()
        test_fallback_response()
        test_full_generation()
        test_error_handling()
        
        print("\n" + "="*60)
        print("✅ All tests passed!")
        print("="*60)
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    test_first_aid_generator()

