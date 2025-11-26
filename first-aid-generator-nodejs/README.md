# First-Aid Generator - Node.js Implementation

**Demonstrates ISOLATE, INSTRUMENT, VALIDATE, CONSTRAIN principles in Node.js**

This implementation addresses the **Python tooling mismatch** problem by showing how to achieve production-grade observability and reliability in Node.js without depending on Python-only libraries.

## 🎯 Key Principles Demonstrated

### ✅ ISOLATE
- **Frozen model parameters**: `temperature=0.0`, `maxTokens=2000` for reproducibility
- **Prompt hashing**: MD5 hash of prompts for tracking and reproducibility
- **Minimal reproducible prompts**: Structured prompt building with context

### ✅ INSTRUMENT
- **Structured logging**: OpenTelemetry-friendly JSON format
- **Full telemetry**: Captures prompt, retrieval docs, model params, token counts, response, duration
- **Unified format**: Same telemetry format as Python tools, enabling unified observability
- **Logs to file**: `llm_trace.log` with JSONL format (easy to parse)

### ✅ VALIDATE
- **AJV JSON schema validation**: Uses AJV (Node.js equivalent of Python's jsonschema)
- **Schema enforcement**: Validates response structure against JSON schema
- **Catalog validation**: Detects hallucination patterns
- **Safe fallback**: Returns catalog data if validation fails (like "NOT_FOUND" pattern)

### ✅ CONSTRAIN
- **Deterministic params**: Frozen temperature and max tokens
- **JSON schema in prompt**: Explicit instruction to return JSON conforming to schema
- **Retrieval system**: Grounds answers in catalog data (no Python dependencies)

## 🔧 Addressing Python Tooling Mismatch

### Problem
All GenAI frameworks are born in Python. As a Node.js engineer, you face:
- Unreliable SDKs
- Missing features
- Outdated clients
- Poor streaming support
- Incompatible tracing systems

### Solution Implemented

#### 1. **Raw HTTP API Calls** (instead of SDK)
```javascript
// llm-wrapper.js uses raw fetch() instead of SDK
const response = await fetch(url, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(requestBody)
});
```

**Why:**
- More reliable than SDKs
- Full control over request/response
- Better error handling
- Can compare raw responses vs SDK behavior (VALIDATE principle)

#### 2. **Unified Telemetry Format**
```javascript
// logger.js emits OpenTelemetry-friendly format
{
  timestamp: "...",
  level: "INFO",
  service: "first-aid-generator",
  component: "llm-wrapper",
  trace: { ... }
}
```

**Why:**
- Same format as Python tools
- Can be consumed by OpenTelemetry collectors
- Works with observability platforms (Datadog, New Relic, etc.)
- Enables unified observability across Python and Node.js services

#### 3. **Proper Node.js Libraries**
- **AJV** for JSON schema validation (like jsonschema in Python)
- **Winston** for structured logging
- **Express** for API server

**Why:**
- Native Node.js libraries
- No Python dependencies
- Production-ready
- Well-maintained

#### 4. **Microservice Architecture Ready**
The code is structured to:
- Call Python microservices only when absolutely needed (e.g., advanced LangChain pipelines)
- Maintain full observability in Node.js
- Use raw HTTP APIs where SDKs lack features

## 📁 Project Structure

```
first-aid-generator-nodejs/
├── server.js          # Express API server
├── llm-wrapper.js     # LLM wrapper with instrumentation (ISOLATE, INSTRUMENT)
├── logger.js          # Structured logger (INSTRUMENT)
├── validator.js       # JSON schema validation with AJV (VALIDATE)
├── retriever.js       # Catalog retrieval system (CONSTRAIN)
├── catalog.js         # First-aid catalog data
├── generator.js       # Main generator function (all principles)
├── package.json       # Dependencies
└── README.md          # This file
```

## 🚀 Installation

```bash
cd first-aid-generator-nodejs
npm install
```

## ⚙️ Configuration

Set your Gemini API key:

```bash
export GEMINI_API_KEY=your_key_here
# or
export GOOGLE_API_KEY=your_key_here
```

Or create a `.env` file:
```
GEMINI_API_KEY=your_key_here
```

## 🏃 Running

```bash
# Development (with auto-reload)
npm run dev

# Production
npm start
```

Server runs on `http://localhost:3000`

## 📡 API Endpoints

### POST `/api/generate`
Generate first-aid guidance.

**Request:**
```json
{
  "situation": "severe bleeding from deep cut",
  "region": "United States",
  "ageGroup": "Adult"
}
```

**Response:**
```json
{
  "text": "## 🩺 IMMEDIATE ACTIONS\n...",
  "tokens": {
    "input": 245,
    "output": 180,
    "total": 425
  },
  "validation": {
    "passed": true,
    "errors": [],
    "warnings": []
  },
  "fallbackUsed": false,
  "debug": {
    "promptHash": "a3f5b2c1",
    "durationMs": 1234.5,
    "modelId": "gemini-2.5-flash-lite"
  }
}
```

### GET `/api/regions`
Get available regions and emergency contacts.

### GET `/health`
Health check endpoint.

## 📊 Observability

### Structured Logs
All LLM calls are logged to `llm_trace.log` in JSONL format:

```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "level": "INFO",
  "service": "first-aid-generator",
  "component": "llm-wrapper",
  "trace": {
    "modelId": "gemini-2.5-flash-lite",
    "promptHash": "a3f5b2c1",
    "promptText": "...",
    "responseText": "...",
    "inputTokens": 245,
    "outputTokens": 180,
    "totalTokens": 425,
    "temperature": 0.0,
    "maxTokens": 2000,
    "durationMs": 1234.5,
    "retrievedContext": [...],
    "validationPassed": true,
    "validationErrors": null
  }
}
```

### OpenTelemetry Integration
The log format is OpenTelemetry-friendly. You can:
- Export to OpenTelemetry collectors
- Use with observability platforms
- Integrate with existing Python tooling
- Maintain unified observability across services

## 🔍 Comparison with Python Version

| Feature | Python Version | Node.js Version |
|---------|---------------|-----------------|
| **ISOLATE** | ✅ Frozen params, prompt hashing | ✅ Same (raw HTTP API) |
| **INSTRUMENT** | ✅ Structured logs | ✅ OpenTelemetry-friendly format |
| **VALIDATE** | ⚠️ Manual validation | ✅ AJV (proper library) |
| **CONSTRAIN** | ✅ Retrieval + schema | ✅ Same (no Python deps) |
| **API Client** | Python SDK | Raw HTTP (more reliable) |
| **Dependencies** | Python ecosystem | Node.js ecosystem |

## 🎓 Key Takeaways

1. **You can have production-grade observability without Python**
   - Use raw HTTP APIs where SDKs are unreliable
   - Implement unified telemetry format
   - Use proper Node.js libraries (AJV, Winston)

2. **ISOLATE, INSTRUMENT, VALIDATE, CONSTRAIN work in any language**
   - Principles are language-agnostic
   - Implementation details differ, but concepts are the same

3. **Microservice architecture enables best of both worlds**
   - Use Node.js for most services
   - Call Python microservices only when needed (advanced LangChain)
   - Maintain unified observability

4. **Raw HTTP APIs can be more reliable than SDKs**
   - Full control over requests/responses
   - Better error handling
   - Easier to debug and validate

## 📚 Dependencies

- **express**: Web framework
- **ajv**: JSON schema validation (VALIDATE principle)
- **winston**: Structured logging (INSTRUMENT principle)
- **cors**: CORS middleware
- **dotenv**: Environment variable management

## 🔗 Related

- Python version: `../first-aid-generator-fixed/`
- Bad version (for comparison): `../first-aid-generator-bad/`

## 📝 License

MIT

