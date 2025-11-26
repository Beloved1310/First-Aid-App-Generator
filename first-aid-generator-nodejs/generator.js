/**
 * First-Aid Response Generator
 * 
 * Implements all four principles:
 * - ISOLATE: Frozen params, prompt hashing
 * - INSTRUMENT: Full structured logging
 * - VALIDATE: JSON schema validation with AJV
 * - CONSTRAIN: Retrieval + JSON schema in prompt
 */

import { LLMWrapper } from './llm-wrapper.js';
import { FirstAidRetriever } from './retriever.js';
import { validateResponseStructure, validateAgainstCatalog } from './validator.js';
import { FIRST_AID_CATALOG, EMERGENCY_CONTACTS } from './catalog.js';
import { StructuredLogger } from './logger.js';

const logger = new StructuredLogger();

/**
 * Generate first-aid response with full instrumentation and validation
 * 
 * @param {LLMWrapper} llmWrapper - LLM wrapper instance
 * @param {FirstAidRetriever} retriever - Retriever instance
 * @param {string} situation - Emergency situation
 * @param {string} region - Region
 * @param {string} ageGroup - Age group
 * @returns {Promise<Object>} Response with text, tokens, trace, validation
 */
export async function generateWithFunctionCalling(llmWrapper, retriever, situation, region, ageGroup) {
  // CONSTRAIN: Retrieve relevant context
  const retrievedContext = retriever.search(situation, ageGroup);
  logger.logInfo(`Retrieved ${retrievedContext.length} context items`);
  
  // CONSTRAIN: Build structured prompt with JSON schema
  const systemInstruction = `You are a certified first aid expert. Provide emergency guidance in JSON format with the following structure:
{
    "immediate_actions": ["action1", "action2", ...],
    "step_by_step": ["step1", "step2", ...],
    "when_to_seek_help": ["condition1", "condition2", ...],
    "warnings": ["warning1", "warning2", ...],
    "emergency_contact": "contact number"
}

Only provide information that is standard first-aid procedure. Do not suggest medications, prescriptions, or advanced medical procedures.`;
  
  const userPrompt = `SITUATION: ${situation}
REGION: ${region}
AGE GROUP: ${ageGroup}

Provide first-aid guidance in the JSON format specified above. Base your response on standard first-aid procedures only.`;
  
  // Generate response
  const result = await llmWrapper.generate(
    userPrompt,
    systemInstruction,
    retrievedContext
  );
  
  // VALIDATE: Handle errors with safe fallback
  if (result.error) {
    logger.logError('LLM call failed, using safety fallback');
    return {
      text: generateFallbackResponse(situation, region, ageGroup, retriever),
      tokens: result.tokens,
      trace: result.trace,
      error: result.error,
      fallbackUsed: true,
      validation: { passed: true, errors: [], warnings: [] }
    };
  }
  
  // VALIDATE: Validate response structure
  const { isValid, errors, parsedJson } = validateResponseStructure(result.text);
  const { isValid: isCatalogValid, warnings } = validateAgainstCatalog(
    result.text,
    situation,
    ageGroup,
    FIRST_AID_CATALOG
  );
  
  // Update trace with validation results
  result.trace.validationPassed = isValid && isCatalogValid;
  result.trace.validationErrors = [...errors, ...warnings];
  
  // VALIDATE: Use fallback if validation fails
  if (!isValid || !isCatalogValid) {
    logger.logError(`Validation failed: ${errors.join(', ')} ${warnings.join(', ')}`);
    return {
      text: generateFallbackResponse(situation, region, ageGroup, retriever),
      tokens: result.tokens,
      trace: result.trace,
      error: null,
      fallbackUsed: true,
      validation: {
        passed: false,
        errors,
        warnings
      }
    };
  }
  
  // Format response for display
  const formattedText = formatJsonResponse(parsedJson, region);
  
  return {
    text: formattedText,
    tokens: result.tokens,
    trace: result.trace,
    error: null,
    fallbackUsed: false,
    validation: {
      passed: true,
      errors: [],
      warnings
    },
    parsedJson
  };
}

/**
 * Generate fallback response from catalog
 */
function generateFallbackResponse(situation, region, ageGroup, retriever) {
  const retrieved = retriever.search(situation, ageGroup);
  
  if (retrieved.length > 0) {
    const context = retrieved.join('\n');
    return `## 🩺 IMMEDIATE ACTIONS
Based on standard first-aid procedures:

${context}

## 🚨 EMERGENCY CONTACT
For serious emergencies, call: ${EMERGENCY_CONTACTS[region] || 'your local emergency number'}

⚠️ **Note**: This is general guidance. Always call emergency services for serious situations.`;
  } else {
    return `## 🩺 IMMEDIATE ACTIONS
- Ensure the scene is safe before approaching
- Call emergency services: ${EMERGENCY_CONTACTS[region] || 'your local emergency number'}
- Stay with the person and keep them comfortable
- Monitor their breathing and consciousness

## ⚠️ IMPORTANT
This is general guidance. Always call emergency services for serious situations.`;
  }
}

/**
 * Format JSON response for display
 */
function formatJsonResponse(parsedJson, region) {
  const parts = [];
  
  if (parsedJson.immediate_actions) {
    parts.push('## 🩺 IMMEDIATE ACTIONS');
    parsedJson.immediate_actions.forEach(action => {
      parts.push(`- ${action}`);
    });
    parts.push('');
  }
  
  if (parsedJson.step_by_step) {
    parts.push('## 📋 STEP-BY-STEP INSTRUCTIONS');
    parsedJson.step_by_step.forEach((step, i) => {
      parts.push(`${i + 1}. ${step}`);
    });
    parts.push('');
  }
  
  if (parsedJson.when_to_seek_help) {
    parts.push('## 🚨 WHEN TO SEEK HELP');
    parsedJson.when_to_seek_help.forEach(condition => {
      parts.push(`- ${condition}`);
    });
    parts.push('');
  }
  
  if (parsedJson.warnings) {
    parts.push('## ⚠️ IMPORTANT WARNINGS');
    parsedJson.warnings.forEach(warning => {
      parts.push(`- ${warning}`);
    });
    parts.push('');
  }
  
  const emergencyContact = parsedJson.emergency_contact || EMERGENCY_CONTACTS[region] || 'your local emergency number';
  parts.push(`## 🚨 EMERGENCY CONTACT: ${emergencyContact}`);
  
  return parts.join('\n');
}

