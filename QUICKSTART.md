# Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Install and Setup Ollama

1. Download Ollama from [ollama.com](https://ollama.com)
2. Install and start Ollama
3. Pull a model:
   ```bash
   ollama pull llama3
   ```
   Or use another model like `mistral`, `llama2`, etc.

## Step 3: Get Trader Addresses

Since Polymarket's API structure may vary, you have two options:

### Option A: Use Known Trader Addresses
If you know specific trader addresses (Ethereum addresses), use them directly:

```bash
python analyzer.py --traders 0x1234...,0x5678...,0x9abc...
```

### Option B: Find Traders from Polymarket
1. Visit polymarket.com
2. Navigate to leaderboards or top traders section
3. Copy trader addresses (Ethereum addresses)
4. Use them with the `--traders` option

## Step 4: Run Analysis

### Basic Analysis (Top 10)
```bash
python analyzer.py --top 10
```

### Analyze Specific Traders
```bash
python analyzer.py --traders 0x123...,0x456... --model llama3
```

### Save Results
```bash
python analyzer.py --top 10 --output results.json
```

### Without LLM (Faster, Metrics Only)
```bash
python analyzer.py --top 10 --no-llm
```

## Step 5: Adjust API Endpoints (If Needed)

If you encounter API errors, you may need to update the endpoints in `polymarket_client.py`:

1. Check Polymarket's actual API documentation
2. Update the endpoint URLs in the `PolymarketClient` class
3. Adjust the response parsing based on actual API structure

## Common Issues

### "Ollama model not available"
- Run `ollama serve` in a terminal
- Pull the model: `ollama pull llama3`
- Verify: `ollama list`

### "Could not fetch top traders"
- Polymarket API may not expose this endpoint
- Use `--traders` with specific addresses instead

### API 404/403 Errors
- Endpoints may need adjustment
- Check if authentication is required
- Review Polymarket API documentation

## Next Steps

- Customize the analysis prompts in `ollama_analyzer.py`
- Add more metrics in `profitability_analyzer.py`
- Integrate with other data sources
- Build a web interface or dashboard




