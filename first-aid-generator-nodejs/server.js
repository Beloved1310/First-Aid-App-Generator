/**
 * Express Server for First-Aid Generator
 * 
 * Demonstrates production-grade Node.js implementation with:
 * - ISOLATE, INSTRUMENT, VALIDATE, CONSTRAIN principles
 * - Addresses Python tooling mismatch
 */

import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { LLMWrapper } from './llm-wrapper.js';
import { FirstAidRetriever } from './retriever.js';
import { FIRST_AID_CATALOG, EMERGENCY_CONTACTS } from './catalog.js';
import { generateWithFunctionCalling } from './generator.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Initialize components
const llmWrapper = new LLMWrapper();
const retriever = new FirstAidRetriever(FIRST_AID_CATALOG);

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'first-aid-generator-nodejs' });
});

// Generate first-aid guidance
app.post('/api/generate', async (req, res) => {
  try {
    const { situation, region, ageGroup } = req.body;
    
    // Input validation
    if (!situation || !situation.trim()) {
      return res.status(400).json({
        error: 'Please provide a situation description'
      });
    }
    
    if (!region || !EMERGENCY_CONTACTS[region]) {
      return res.status(400).json({
        error: 'Invalid region'
      });
    }
    
    if (!ageGroup || !['Adult', 'Child'].includes(ageGroup)) {
      return res.status(400).json({
        error: 'Age group must be "Adult" or "Child"'
      });
    }
    
    // Generate response
    const result = await generateWithFunctionCalling(
      llmWrapper,
      retriever,
      situation,
      region,
      ageGroup
    );
    
    // Return response with debug info
    res.json({
      text: result.text,
      tokens: result.tokens,
      validation: result.validation,
      fallbackUsed: result.fallbackUsed,
      debug: {
        promptHash: result.trace.promptHash,
        durationMs: result.trace.durationMs,
        modelId: result.trace.modelId
      }
    });
    
  } catch (error) {
    console.error('Error generating response:', error);
    res.status(500).json({
      error: 'Internal server error',
      message: error.message
    });
  }
});

// Get available regions
app.get('/api/regions', (req, res) => {
  res.json({
    regions: Object.keys(EMERGENCY_CONTACTS),
    contacts: EMERGENCY_CONTACTS
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`🚑 First-Aid Generator (Node.js) running on http://localhost:${PORT}`);
  console.log(`✅ Demonstrating: ISOLATE, INSTRUMENT, VALIDATE, CONSTRAIN`);
  console.log(`✅ Addressing Python tooling mismatch`);
});

