/**
 * LLM Wrapper with Full Instrumentation
 * 
 * ISOLATE: Frozen model parameters, prompt hashing for reproducibility
 * INSTRUMENT: Structured logging with OpenTelemetry-friendly format
 * 
 * Addresses Python tooling mismatch by:
 * - Using raw HTTP API calls (more reliable than SDKs)
 * - Implementing full observability without Python dependencies
 * - Creating unified telemetry format
 */

import crypto from 'crypto';
import { StructuredLogger } from './logger.js';

const MODEL_ID = 'gemini-2.5-flash-lite';
const GEMINI_API_BASE = 'https://generativelanguage.googleapis.com/v1beta';

export class LLMWrapper {
  constructor(modelId = MODEL_ID, temperature = 0.0, maxTokens = 2000) {
    this.modelId = modelId;
    this.temperature = temperature; // ISOLATE: Frozen parameter for reproducibility
    this.maxTokens = maxTokens;
    this.logger = new StructuredLogger();
    this.apiKey = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
    
    if (!this.apiKey) {
      console.warn('⚠️  WARNING: No API key found. Set GEMINI_API_KEY or GOOGLE_API_KEY environment variable.');
    }
  }

  /**
   * Generate response with full instrumentation
   * 
   * Uses raw HTTP API instead of SDK to avoid:
   * - Unreliable SDKs
   * - Missing features
   * - Outdated clients
   * - Poor streaming support
   * 
   * @param {string} prompt - User prompt
   * @param {string} systemInstruction - Optional system instruction
   * @param {string[]} retrievedContext - Optional retrieved context
   * @returns {Promise<Object>} Response with text, tokens, trace, error
   */
  async generate(prompt, systemInstruction = null, retrievedContext = null) {
    const startTime = Date.now();
    
    // ISOLATE: Create prompt hash for reproducibility
    const promptHash = crypto.createHash('md5')
      .update(prompt)
      .digest('hex')
      .substring(0, 8);
    
    // Build full prompt with context
    const fullPrompt = this._buildPrompt(prompt, systemInstruction, retrievedContext);
    
    // INSTRUMENT: Create trace object
    const trace = {
      timestamp: new Date().toISOString(),
      modelId: this.modelId,
      promptHash,
      promptText: fullPrompt,
      responseText: '',
      inputTokens: null,
      outputTokens: null,
      totalTokens: null,
      temperature: this.temperature,
      maxTokens: this.maxTokens,
      durationMs: 0,
      retrievedContext,
      error: null,
      validationPassed: null,
      validationErrors: null
    };

    try {
      // Use raw HTTP API instead of SDK (addresses Python tooling mismatch)
      const response = await this._callGeminiAPI(fullPrompt);
      
      const durationMs = Date.now() - startTime;
      const responseText = response.text || '';
      
      // Extract token usage (if available from API)
      let inputTokens, outputTokens, totalTokens;
      if (response.usageMetadata) {
        inputTokens = response.usageMetadata.promptTokenCount;
        outputTokens = response.usageMetadata.candidatesTokenCount;
        totalTokens = response.usageMetadata.totalTokenCount;
      } else {
        // Estimate tokens (rough: 1 token ≈ 4 characters)
        inputTokens = Math.floor(fullPrompt.length / 4);
        outputTokens = Math.floor(responseText.length / 4);
        totalTokens = inputTokens + outputTokens;
      }
      
      // Update trace
      trace.responseText = responseText;
      trace.inputTokens = inputTokens;
      trace.outputTokens = outputTokens;
      trace.totalTokens = totalTokens;
      trace.durationMs = durationMs;
      
      // INSTRUMENT: Log trace
      this.logger.logTrace(trace);
      
      return {
        text: responseText,
        tokens: {
          input: inputTokens,
          output: outputTokens,
          total: totalTokens
        },
        trace,
        error: null
      };
      
    } catch (error) {
      const durationMs = Date.now() - startTime;
      const errorMsg = error.message || String(error);
      
      trace.error = errorMsg;
      trace.durationMs = durationMs;
      
      // INSTRUMENT: Log error trace
      this.logger.logTrace(trace);
      this.logger.logError(`LLM generation failed: ${errorMsg}`);
      
      return {
        text: '',
        tokens: { input: 0, output: 0, total: 0 },
        trace,
        error: errorMsg
      };
    }
  }

  /**
   * Call Gemini API using raw HTTP (more reliable than SDK)
   * 
   * Why raw HTTP instead of SDK:
   * - SDKs in Node.js are often outdated or missing features
   * - Raw HTTP gives full control over request/response
   * - Better error handling and observability
   * - Can compare raw responses vs SDK behavior (VALIDATE principle)
   */
  async _callGeminiAPI(prompt) {
    if (!this.apiKey) {
      throw new Error('API key not configured');
    }

    const url = `${GEMINI_API_BASE}/models/${this.modelId}:generateContent?key=${this.apiKey}`;
    
    // ISOLATE: Frozen parameters in request
    const requestBody = {
      contents: [{
        parts: [{
          text: prompt
        }]
      }],
      generationConfig: {
        temperature: this.temperature, // Frozen for reproducibility
        maxOutputTokens: this.maxTokens
      }
    };

    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(requestBody)
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(`API request failed: ${response.status} ${response.statusText}. ${JSON.stringify(errorData)}`);
    }

    const data = await response.json();
    
    // Extract response text and metadata
    const candidate = data.candidates?.[0];
    if (!candidate || !candidate.content) {
      throw new Error('Invalid API response: no candidate content');
    }

    return {
      text: candidate.content.parts?.[0]?.text || '',
      usageMetadata: data.usageMetadata || null
    };
  }

  /**
   * Build structured prompt with context
   */
  _buildPrompt(userPrompt, systemInstruction, retrievedContext) {
    const parts = [];
    
    if (systemInstruction) {
      parts.push(`SYSTEM INSTRUCTION: ${systemInstruction}\n`);
    }
    
    if (retrievedContext && retrievedContext.length > 0) {
      parts.push('RELEVANT FIRST-AID INFORMATION:');
      retrievedContext.forEach((ctx, i) => {
        parts.push(`${i + 1}. ${ctx}`);
      });
      parts.push('');
    }
    
    parts.push(`USER REQUEST: ${userPrompt}`);
    
    return parts.join('\n');
  }
}

