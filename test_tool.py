"""
Test script to verify the tool works with mock data
"""
from profitability_analyzer import ProfitabilityAnalyzer
from ollama_analyzer import OllamaAnalyzer
from utils import normalize_address, format_pnl

# Test address validation
print("Testing address validation...")
test_addresses = [
    "0x1234567890123456789012345678901234567890",
    "1234567890123456789012345678901234567890",
    "0xABC",
    ""
]

for addr in test_addresses:
    normalized = normalize_address(addr)
    print(f"  {addr[:30]:30} -> {normalized}")

# Test profitability analyzer with mock data
print("\nTesting profitability analyzer...")
analyzer = ProfitabilityAnalyzer()

mock_trader_data = {
    'address': '0x1234567890123456789012345678901234567890',
    'trades': [
        {'cost': 100, 'proceeds': 150, 'pnl': 50},
        {'cost': 200, 'proceeds': 180, 'pnl': -20},
        {'cost': 50, 'proceeds': 75, 'pnl': 25},
    ],
    'positions': [
        {'cost_basis': 100, 'current_value': 120},
    ],
    'stats': {}
}

metrics = analyzer.calculate_metrics(mock_trader_data)
print(f"  Total PnL: ${metrics['total_pnl']:,.2f}")
print(f"  ROI: {metrics['roi']:.2f}%")
print(f"  Win Rate: {metrics['win_rate']:.1f}%")
print(f"  Total Trades: {metrics['total_trades']}")

# Test Ollama connection
print("\nTesting Ollama connection...")
llm_analyzer = OllamaAnalyzer(model="llama3.2")
if llm_analyzer.check_model_available():
    print("  [OK] Ollama model 'llama3.2' is available")
    
    # Test a simple analysis
    print("  Testing LLM analysis...")
    try:
        analysis = llm_analyzer.analyze_trader(metrics, mock_trader_data.get('trades', []))
        print(f"  [OK] LLM analysis completed")
        print(f"  Strategy: {analysis.get('strategy', 'N/A')[:100]}...")
    except Exception as e:
        print(f"  [ERROR] LLM analysis error: {e}")
else:
    print("  [ERROR] Ollama model not available")

print("\n[OK] All tests completed!")

