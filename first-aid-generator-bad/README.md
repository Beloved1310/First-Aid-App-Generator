# First-Aid Generator (Bad Implementation)

This is a **minimal, intentionally bad implementation** for demonstrating LLM debugging issues.

## Problems with this implementation:

- ❌ **No logging**: Only prints prompt and response, no structured logging
- ❌ **No validation**: Doesn't check inputs or API responses
- ❌ **Raw prompt concatenation**: Just concatenates strings without structure
- ❌ **No instrumentation**: No token counting, no performance metrics
- ❌ **No constraints**: Model can hallucinate features not in the catalog
- ❌ **No isolation**: Model parameters not frozen, no prompt snapshots
- ❌ **No test harness**: No way to reproduce or test responses
- ❌ **No error handling**: Crashes on API errors
- ❌ **No response validation**: Doesn't check if response matches expected format

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Set your Gemini API key:
```bash
export GEMINI_API_KEY=your_key_here
```

Run:
```bash
streamlit run app.py
```

## Demo Use Case

This version demonstrates:
- Model hallucinating product features
- No way to debug what went wrong
- No reproducibility
- Poor error handling

