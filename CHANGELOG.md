# Changelog

## Recent Enhancements

### New Features

1. **Data Caching System** (`cache_manager.py`)
   - Reduces API calls by caching trader data
   - Configurable TTL (time-to-live)
   - Automatic cache expiration and cleanup
   - Cache statistics tracking

2. **Advanced Metrics** (Enhanced `profitability_analyzer.py`)
   - Sharpe ratio calculation
   - Maximum drawdown analysis
   - Volatility metrics
   - Average return calculations
   - All metrics now displayed in results table

3. **Export Functionality** (`export_manager.py`)
   - Export to JSON format
   - Export to CSV format
   - Export to Excel with multiple sheets
   - Batch export to all formats
   - Preserves LLM insights in exports

4. **Improved Error Handling** (Enhanced `polymarket_client.py`)
   - Automatic retry logic with exponential backoff
   - Better error messages and logging
   - Graceful degradation on API failures
   - Configurable timeout settings

5. **Logging System** (`logger_config.py`)
   - Comprehensive logging to files and console
   - Configurable log levels (DEBUG, INFO, WARNING, ERROR)
   - Daily log file rotation
   - Structured log format

6. **Enhanced Configuration**
   - Environment variable support for all settings
   - Cache TTL configuration
   - Log level configuration
   - API URL customization

### Improvements

- Better integration between components
- More robust error handling throughout
- Enhanced CLI options and flexibility
- Improved documentation in README
- Better code organization and structure

### Usage Examples

```bash
# Use caching (default)
python analyzer.py --top 10

# Disable caching
python analyzer.py --top 10 --no-cache

# Custom cache TTL
python analyzer.py --top 10 --cache-ttl 2

# Export to Excel
python analyzer.py --top 10 --export-format excel

# Export to all formats
python analyzer.py --top 10 --export-format all --output results

# Debug mode with verbose logging
python analyzer.py --top 10 --log-level DEBUG
```

### Dependencies Added

- `openpyxl>=3.1.0` - For Excel export functionality

