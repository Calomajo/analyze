# Polymarket Trader Analyzer

A tool to analyze the most profitable traders on Polymarket using local LLM (Ollama) for advanced insights.

## Features

- Fetches trader data from Polymarket API
- Calculates profitability metrics (PnL, ROI, win rate, Sharpe ratio, max drawdown)
- Uses Ollama LLM for pattern recognition and strategy analysis
- Ranks traders by profitability
- Generates detailed reports with LLM insights
- **Data caching** to reduce API calls and improve performance
- **Export functionality** (JSON, CSV, Excel formats)
- **Advanced error handling** with automatic retry logic
- **Comprehensive logging** for debugging and monitoring

## Prerequisites

1. **Ollama**: Install from [ollama.com](https://ollama.com)
   - After installation, pull a model: `ollama pull llama3` (or another model of your choice)

2. **Python 3.8+**

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file (optional) for configuration:
```
POLYMARKET_API_URL=https://api.polymarket.com
OLLAMA_MODEL=llama3
CURSOR_MODEL=gpt-4o-mini
AI_ANALYZER=ollama  # or 'cursor'
CURSOR_API_KEY=your-cursor-api-key-here  # Required for Cursor analyzer
CURSOR_API_BASE_URL=https://api.cursor.com/v1  # Optional, defaults to this
CACHE_TTL_HOURS=1
LOG_LEVEL=INFO
```

## Usage

### Basic Analysis
```bash
python analyzer.py --top 10
```

### Analyze Specific Traders
```bash
python analyzer.py --traders trader1,trader2,trader3
```

### Using Cursor AI Analyzer
```bash
# Use Cursor AI (OpenAI) instead of Ollama
python analyzer.py --analyzer cursor --top 10

# Use specific OpenAI model
python analyzer.py --analyzer cursor --model gpt-4o-mini --top 20
```

**Note:** For Cursor analyzer, set `CURSOR_API_KEY` environment variable:
```bash
export CURSOR_API_KEY=your-cursor-api-key-here
# Or add to .env file
```

### Custom LLM Model
```bash
# For Ollama
python analyzer.py --analyzer ollama --model mistral --top 20

# For Cursor/OpenAI
python analyzer.py --analyzer cursor --model gpt-4o --top 20
```

### Export Results
```bash
# Export to JSON
python analyzer.py --top 10 --output results.json

# Export to CSV
python analyzer.py --top 10 --export-format csv --output results.csv

# Export to Excel
python analyzer.py --top 10 --export-format excel --output results.xlsx

# Export to all formats
python analyzer.py --top 10 --export-format all
```

### Options
- `--top N`: Analyze top N traders (default: 10)
- `--traders LIST`: Comma-separated list of specific trader addresses
- `--analyzer {ollama,cursor}`: AI analyzer to use (default: ollama)
- `--model MODEL`: Model to use (Ollama model name or OpenAI model like gpt-4o-mini)
- `--no-llm`: Skip LLM analysis, only show metrics
- `--output FILE`: Save results to file
- `--export-format FORMAT`: Export format (json, csv, excel, all)
- `--api-url URL`: Custom Polymarket API URL
- `--cache-ttl HOURS`: Cache time-to-live in hours (default: 1)
- `--no-cache`: Disable caching
- `--log-level LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## How It Works

1. **Data Collection**: Fetches trader positions and trade history from Polymarket API
   - Uses intelligent caching to reduce API calls
   - Automatic retry logic for failed requests
2. **Profitability Calculation**: Computes comprehensive metrics:
   - Basic: PnL, ROI, win rate, total volume
   - Advanced: Sharpe ratio, max drawdown, volatility, average return
3. **Ranking**: Sorts traders by profitability with multiple sorting options
4. **LLM Analysis**: Uses Ollama to identify patterns, strategies, and generate insights
5. **Reporting**: Displays results in a formatted table with LLM-generated insights
6. **Export**: Saves results in multiple formats (JSON, CSV, Excel)

## Example Output

The tool will display:
- Trader rankings by profitability
- Key metrics (PnL, ROI, win rate, total trades)
- LLM-generated insights about trading patterns
- Strategy recommendations

## API Notes

**Important**: The Polymarket API endpoints in this tool are based on common REST API patterns. You may need to adjust the endpoints in `polymarket_client.py` based on:

1. **Actual Polymarket API structure**: Polymarket may use GraphQL instead of REST, or different endpoint paths
2. **Authentication**: Some endpoints may require API keys
3. **Rate limits**: Be mindful of API rate limits when fetching multiple traders

To find the correct endpoints:
- Check [Polymarket API documentation](https://docs.polymarket.com)
- Use browser developer tools to inspect network requests on polymarket.com
- Consider using Polymarket's GraphQL API if available

## Troubleshooting

### Ollama not found
- Ensure Ollama is installed and running: `ollama serve`
- Pull the model: `ollama pull llama3`
- Check available models: `ollama list`

### API errors
- Verify Polymarket API endpoints are correct
- Check if authentication is required
- Review rate limits and add delays if needed

### No trader data
- Polymarket API may not expose trader addresses directly
- You may need to provide trader addresses manually using `--traders`
- Consider using Polymarket's leaderboard or community data sources

