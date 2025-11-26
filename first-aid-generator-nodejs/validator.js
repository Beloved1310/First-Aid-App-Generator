/**
 * JSON Schema Validator using AJV
 * 
 * VALIDATE: Uses AJV (Node.js equivalent of Python's jsonschema)
 * 
 * Addresses Python tooling mismatch by:
 * - Using proper Node.js validation library (AJV)
 * - Comparing raw HTTP responses vs expected schema
 * - Providing safe fallback on validation failure
 */

import Ajv from 'ajv';
import addFormats from 'ajv-formats';

const ajv = new Ajv({ allErrors: true, strict: false });
addFormats(ajv);

// JSON Schema for first-aid response
export const FIRST_AID_RESPONSE_SCHEMA = {
  type: 'object',
  properties: {
    immediate_actions: {
      type: 'array',
      items: { type: 'string' }
    },
    step_by_step: {
      type: 'array',
      items: { type: 'string' }
    },
    when_to_seek_help: {
      type: 'array',
      items: { type: 'string' }
    },
    warnings: {
      type: 'array',
      items: { type: 'string' }
    },
    emergency_contact: {
      type: 'string'
    }
  },
  required: ['immediate_actions', 'step_by_step', 'when_to_seek_help', 'warnings']
};

// Compile schema once for performance
const validateSchema = ajv.compile(FIRST_AID_RESPONSE_SCHEMA);

/**
 * Validate response structure against JSON schema
 * 
 * VALIDATE principle: Uses AJV (like AJV in TypeScript, jsonschema in Python)
 * 
 * @param {string} responseText - Raw response text from LLM
 * @returns {Object} { isValid, errors, parsedJson }
 */
export function validateResponseStructure(responseText) {
  const errors = [];
  
  try {
    // Try to extract JSON from response
    const jsonStart = responseText.indexOf('{');
    const jsonEnd = responseText.lastIndexOf('}') + 1;
    
    if (jsonStart >= 0 && jsonEnd > jsonStart) {
      const jsonStr = responseText.substring(jsonStart, jsonEnd);
      const parsed = JSON.parse(jsonStr);
      
      // VALIDATE: Use AJV to validate against schema
      const isValid = validateSchema(parsed);
      
      if (!isValid) {
        // Collect all validation errors
        validateSchema.errors.forEach(err => {
          errors.push(`Schema validation error: ${err.instancePath} ${err.message}`);
        });
        return { isValid: false, errors, parsedJson: null };
      }
      
      return { isValid: true, errors: [], parsedJson: parsed };
    } else {
      errors.push('Response is not in JSON format');
      return { isValid: false, errors, parsedJson: null };
    }
    
  } catch (error) {
    if (error instanceof SyntaxError) {
      errors.push(`Invalid JSON: ${error.message}`);
    } else {
      errors.push(`Validation error: ${error.message}`);
    }
    return { isValid: false, errors, parsedJson: null };
  }
}

/**
 * Validate response against catalog to prevent hallucination
 * 
 * CONSTRAIN principle: Ensures response is grounded in catalog data
 * 
 * @param {string} responseText - Response text
 * @param {string} situation - User situation
 * @param {string} ageGroup - Age group
 * @param {Object} catalog - First-aid catalog
 * @returns {Object} { isValid, warnings }
 */
export function validateAgainstCatalog(responseText, situation, ageGroup, catalog) {
  const warnings = [];
  const situationLower = situation.toLowerCase();
  
  // Find relevant catalog entry
  let relevantType = null;
  for (const [emergencyType, data] of Object.entries(catalog)) {
    const keywords = data.keywords || [];
    if (keywords.some(keyword => situationLower.includes(keyword))) {
      relevantType = emergencyType;
      break;
    }
  }
  
  if (!relevantType) {
    warnings.push('No catalog match found - cannot validate against catalog');
    return { isValid: true, warnings };
  }
  
  // Check for hallucination patterns
  const catalogData = catalog[relevantType][ageGroup.toLowerCase()] || {};
  const catalogText = JSON.stringify(catalogData).toLowerCase();
  
  const hallucinationKeywords = [
    'surgery', 'prescription', 'medication', 'injection', 'iv', 'intravenous'
  ];
  
  const responseLower = responseText.toLowerCase();
  for (const keyword of hallucinationKeywords) {
    if (responseLower.includes(keyword) && !catalogText.includes(keyword)) {
      warnings.push(`Response mentions '${keyword}' which is not in catalog - possible hallucination`);
    }
  }
  
  return { isValid: warnings.length === 0, warnings };
}

