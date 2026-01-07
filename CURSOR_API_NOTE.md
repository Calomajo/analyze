# Cursor API Key Usage

## Issue
The Cursor Agent API key you provided (`key_80c8550b...`) is designed for the **Cursor Agent API**, which is used for managing background agents, not for chat completions.

## Solutions

### Option 1: Use OpenAI API Key (Recommended)
The Cursor analyzer can work with a standard OpenAI API key:
1. Get an OpenAI API key from https://platform.openai.com/account/api-keys
2. Set it as `CURSOR_API_KEY` in your environment
3. The analyzer will use it with OpenAI's endpoint

### Option 2: Check Cursor's Chat API
If Cursor has a separate chat/completions API endpoint, we can update the code to use it. Currently, the code tries:
- OpenAI endpoint (`https://api.openai.com/v1`)
- Cursor endpoint (`https://api.cursor.com/v1`) - but this doesn't have chat completions

### Option 3: Use Ollama Instead
You can use the Ollama analyzer which doesn't require an API key:
```bash
python analyzer.py --analyzer ollama --top 10
```

## Current Status
The Cursor Agent API key format suggests it's for agent management, not chat. To use AI analysis, you'll need either:
- An OpenAI API key, OR
- Use the Ollama analyzer (local, no API key needed)

