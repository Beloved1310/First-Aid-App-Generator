/**
 * Structured Logger - OpenTelemetry-Friendly Format
 * 
 * INSTRUMENT: Creates structured logs that can be consumed by:
 * - OpenTelemetry collectors
 * - Observability platforms (Datadog, New Relic, etc.)
 * - Unified logging systems
 * 
 * Addresses Python tooling mismatch by providing same telemetry
 * format that Python tools emit, but in Node.js
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export class StructuredLogger {
  constructor(logFile = 'llm_trace.log') {
    this.logFile = path.join(__dirname, logFile);
    this.ensureLogFile();
  }

  ensureLogFile() {
    if (!fs.existsSync(this.logFile)) {
      fs.writeFileSync(this.logFile, '');
    }
  }

  /**
   * Log structured trace in OpenTelemetry-friendly JSON format
   * 
   * Format matches what Python tools emit, enabling unified observability
   */
  logTrace(trace) {
    const logEntry = {
      timestamp: trace.timestamp,
      level: trace.error ? 'ERROR' : 'INFO',
      service: 'first-aid-generator',
      component: 'llm-wrapper',
      trace: {
        modelId: trace.modelId,
        promptHash: trace.promptHash,
        promptText: trace.promptText,
        responseText: trace.responseText,
        inputTokens: trace.inputTokens,
        outputTokens: trace.outputTokens,
        totalTokens: trace.totalTokens,
        temperature: trace.temperature,
        maxTokens: trace.maxTokens,
        durationMs: trace.durationMs,
        retrievedContext: trace.retrievedContext,
        validationPassed: trace.validationPassed,
        validationErrors: trace.validationErrors
      },
      error: trace.error || null
    };

    // Write as JSON line (JSONL format - easy to parse)
    const logLine = JSON.stringify(logEntry) + '\n';
    fs.appendFileSync(this.logFile, logLine);
    
    // Also log to console in development
    if (process.env.NODE_ENV !== 'production') {
      console.log(`[LLM_TRACE] ${logEntry.level}: ${trace.promptHash} - ${trace.durationMs}ms - ${trace.totalTokens} tokens`);
    }
  }

  logInfo(message) {
    const logEntry = {
      timestamp: new Date().toISOString(),
      level: 'INFO',
      service: 'first-aid-generator',
      message
    };
    
    const logLine = JSON.stringify(logEntry) + '\n';
    fs.appendFileSync(this.logFile, logLine);
    
    if (process.env.NODE_ENV !== 'production') {
      console.log(`[INFO] ${message}`);
    }
  }

  logError(message) {
    const logEntry = {
      timestamp: new Date().toISOString(),
      level: 'ERROR',
      service: 'first-aid-generator',
      message
    };
    
    const logLine = JSON.stringify(logEntry) + '\n';
    fs.appendFileSync(this.logFile, logLine);
    
    console.error(`[ERROR] ${message}`);
  }
}

