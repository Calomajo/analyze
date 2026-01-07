"""
Test Cursor Agent API with mock trader data
This demonstrates the full workflow when API data is unavailable
"""
from profitability_analyzer import ProfitabilityAnalyzer
from cursor_agent_analyzer import CursorAgentAnalyzer
import os

# Set API key
os.environ['CURSOR_API_KEY'] = 'key_80c8550b2977652dd2e44c151c77cc333b3811b86c5ed414fceaa093e6aecf58'

# Create mock trader data for the provided address
mock_trader_data = {
    'address': '0x2005d16a84ceefa912d4e380cd32e7ff827875ea',
    'trades': [
        {'cost': 5000, 'proceeds': 7500, 'pnl': 2500},
        {'cost': 3000, 'proceeds': 3500, 'pnl': 500},
        {'cost': 2000, 'proceeds': 2400, 'pnl': 400},
        {'cost': 1500, 'proceeds': 1200, 'pnl': -300},
        {'cost': 1000, 'proceeds': 1500, 'pnl': 500},
    ],
    'positions': [
        {'cost_basis': 2000, 'current_value': 2500},
    ],
    'stats': {}
}

print("Testing Cursor Agent API with Mock Trader Data\n")
print("=" * 60)
print(f"Trader Address: {mock_trader_data['address']}")
print("=" * 60)

# Initialize components
analyzer = ProfitabilityAnalyzer()

try:
    llm_analyzer = CursorAgentAnalyzer()
    print("\n[OK] Cursor Agent Analyzer initialized")
    print(f"Data directory: {llm_analyzer.data_dir}")
    
    # Check if API is available
    print("\nChecking Cursor Agent API availability...")
    if llm_analyzer.check_model_available():
        print("  [OK] Cursor Agent API is accessible")
        
        # Calculate metrics
        print("\nCalculating trader metrics...")
        metrics = analyzer.calculate_metrics(mock_trader_data)
        print(f"  Total PnL: ${metrics['total_pnl']:,.2f}")
        print(f"  ROI: {metrics['roi']:,.2f}%")
        print(f"  Win Rate: {metrics['win_rate']:.1f}%")
        print(f"  Total Trades: {metrics['total_trades']}")
        print(f"  Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}")
        
        # LLM analysis using Cursor Agent API
        print("\n" + "=" * 60)
        print("Creating Cursor Agent for analysis...")
        print("=" * 60)
        print("\nNote: Cursor Agent API requires a GitHub repository.")
        print("The agent will write data files and attempt to analyze them.")
        print("If repository is not configured, agent creation will fail.\n")
        
        analysis = llm_analyzer.analyze_trader(metrics, mock_trader_data.get('trades', []))
        
        print("\n" + "=" * 60)
        print("Analysis Results:")
        print("=" * 60)
        print(f"\nStrategy: {analysis.get('strategy', 'N/A')}")
        print(f"\nInsights: {analysis.get('insights', 'N/A')}")
        print(f"\nRisk Assessment: {analysis.get('risk_assessment', 'N/A')}")
        
        print("\n" + "=" * 60)
        print("[OK] Cursor Agent API test completed!")
        print("=" * 60)
    else:
        print("  [ERROR] Cursor Agent API not available")
        print("  Check your API key")
        
except Exception as e:
    print(f"\n[ERROR] Failed: {e}")
    import traceback
    traceback.print_exc()

