"""
Test the full workflow with mock trader data
"""
from polymarket_client import PolymarketClient
from profitability_analyzer import ProfitabilityAnalyzer
from ollama_analyzer import OllamaAnalyzer

# Create mock trader data
mock_traders = [
    {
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
    },
    {
        'address': '0x2222222222222222222222222222222222222222',
        'trades': [
            {'cost': 5000, 'proceeds': 6000, 'pnl': 1000},
            {'cost': 3000, 'proceeds': 2800, 'pnl': -200},
            {'cost': 2000, 'proceeds': 2500, 'pnl': 500},
        ],
        'positions': [],
        'stats': {}
    },
    {
        'address': '0x3333333333333333333333333333333333333333',
        'trades': [
            {'cost': 100, 'proceeds': 120, 'pnl': 20},
            {'cost': 150, 'proceeds': 140, 'pnl': -10},
            {'cost': 200, 'proceeds': 180, 'pnl': -20},
        ],
        'positions': [],
        'stats': {}
    }
]

print("Testing Full Workflow with Mock Data\n")
print("=" * 60)

# Initialize components
analyzer = ProfitabilityAnalyzer()
llm_analyzer = OllamaAnalyzer(model="llama3.2")

# Process each trader
all_metrics = []
llm_analyses = {}

for trader_data in mock_traders:
    print(f"\nProcessing trader: {trader_data['address'][:20]}...")
    
    # Calculate metrics
    metrics = analyzer.calculate_metrics(trader_data)
    all_metrics.append(metrics)
    
    print(f"  PnL: ${metrics['total_pnl']:,.2f}")
    print(f"  ROI: {metrics['roi']:.2f}%")
    print(f"  Win Rate: {metrics['win_rate']:.1f}%")
    
    # LLM analysis
    if llm_analyzer.check_model_available():
        print("  Running LLM analysis...")
        analysis = llm_analyzer.analyze_trader(metrics, trader_data.get('trades', []))
        llm_analyses[trader_data['address']] = analysis
        print(f"  Strategy identified: {analysis.get('strategy', 'N/A')[:80]}...")

# Rank traders
print("\n" + "=" * 60)
print("Ranking Traders by Profitability")
print("=" * 60)

ranked_traders = analyzer.rank_traders(all_metrics, sort_by='total_pnl')

print("\nRank | Address                    | PnL        | ROI    | Win Rate")
print("-" * 70)
for trader in ranked_traders:
    rank = trader.get('rank', 'N/A')
    addr = trader.get('address', 'Unknown')[:24]
    pnl = trader.get('total_pnl', 0)
    roi = trader.get('roi', 0)
    win_rate = trader.get('win_rate', 0)
    print(f"{rank:4} | {addr:24} | ${pnl:8,.2f} | {roi:5.2f}% | {win_rate:5.1f}%")

# Cross-trader analysis
if llm_analyzer.check_model_available() and len(ranked_traders) > 1:
    print("\n" + "=" * 60)
    print("Cross-Trader Pattern Analysis")
    print("=" * 60)
    
    cross_analysis = llm_analyzer.analyze_multiple_traders(ranked_traders)
    
    if cross_analysis:
        print("\nCommon Patterns:")
        print(cross_analysis.get('common_patterns', 'N/A')[:300])
        print("\nSuccess Factors:")
        print(cross_analysis.get('success_factors', 'N/A')[:300])

print("\n" + "=" * 60)
print("[OK] Full workflow test completed successfully!")
print("=" * 60)



