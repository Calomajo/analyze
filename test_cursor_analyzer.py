"""
Test the Cursor analyzer with mock trader data
"""
from profitability_analyzer import ProfitabilityAnalyzer
from cursor_analyzer import CursorAnalyzer
import os

# Set API key
os.environ['CURSOR_API_KEY'] = 'key_80c8550b2977652dd2e44c151c77cc333b3811b86c5ed414fceaa093e6aecf58'

# Create mock trader data
mock_trader_data = {
    'address': '0x1111111111111111111111111111111111111111',
    'trades': [
        {'cost': 1000, 'proceeds': 1500, 'pnl': 500},
        {'cost': 2000, 'proceeds': 2200, 'pnl': 200},
        {'cost': 500, 'proceeds': 600, 'pnl': 100},
        {'cost': 300, 'proceeds': 250, 'pnl': -50},
    ],
    'positions': [
        {'cost_basis': 1000, 'current_value': 1200},
    ],
    'stats': {}
}

print("Testing Cursor Analyzer with Mock Data\n")
print("=" * 60)

# Initialize components
analyzer = ProfitabilityAnalyzer()

try:
    # Try with explicit OpenAI endpoint first
    print("Attempting to initialize Cursor analyzer...")
    print("Note: Cursor Agent API keys may not work with OpenAI endpoints.")
    print("If this fails, you may need an OpenAI API key instead.\n")
    
    llm_analyzer = CursorAnalyzer(
        model="gpt-4o-mini",
        base_url="https://api.openai.com/v1"  # Explicitly use OpenAI endpoint
    )
    print("Cursor analyzer initialized")
    
    # Check if API is available
    print("\nChecking Cursor API availability...")
    if llm_analyzer.check_model_available():
        print("  [OK] Cursor API is available")
        
        # Calculate metrics
        print("\nCalculating trader metrics...")
        metrics = analyzer.calculate_metrics(mock_trader_data)
        print(f"  Total PnL: ${metrics['total_pnl']:,.2f}")
        print(f"  ROI: {metrics['roi']:,.2f}%")
        print(f"  Win Rate: {metrics['win_rate']:.1f}%")
        print(f"  Total Trades: {metrics['total_trades']}")
        
        # LLM analysis
        print("\nRunning Cursor AI analysis...")
        analysis = llm_analyzer.analyze_trader(metrics, mock_trader_data.get('trades', []))
        
        print("\n" + "=" * 60)
        print("Analysis Results:")
        print("=" * 60)
        print(f"\nStrategy: {analysis.get('strategy', 'N/A')}")
        print(f"\nInsights: {analysis.get('insights', 'N/A')}")
        print(f"\nRisk Assessment: {analysis.get('risk_assessment', 'N/A')}")
        
        print("\n" + "=" * 60)
        print("[OK] Cursor analyzer test completed successfully!")
        print("=" * 60)
    else:
        print("  [ERROR] Cursor API not available")
        print("  Check your API key and endpoint configuration")
        
except Exception as e:
    print(f"\n[ERROR] Failed to initialize or use Cursor analyzer: {e}")
    import traceback
    traceback.print_exc()

