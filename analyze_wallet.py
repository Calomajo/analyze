from profitability_analyzer import ProfitabilityAnalyzer
from cursor_agent_analyzer import CursorAgentAnalyzer
import json
import os

os.environ['CURSOR_API_KEY'] = 'key_80c8550b2977652dd2e44c151c77cc333b3811b86c5ed414fceaa093e6aecf58'
os.environ['CURSOR_REPOSITORY_URL'] = 'https://github.com/Calomajo/trader-data-'

# Load trader data
with open('trader_data/trader_0x2005d16a84ceefa912d4e380cd32e7ff827875ea.json') as f:
    data = json.load(f)

analyzer = ProfitabilityAnalyzer()
metrics = analyzer.calculate_metrics(data)

print(f"Analyzing wallet: 0x2005d16a84ceefa912d4e380cd32e7ff827875ea")
print(f"Total PnL: ${metrics['total_pnl']:,.2f}")
print(f"ROI: {metrics['roi']:.2f}%")
print(f"Win Rate: {metrics['win_rate']:.1f}%")
print(f"Total Trades: {metrics['total_trades']}")
print(f"\nCreating Cursor Agent for analysis...\n")

ca = CursorAgentAnalyzer()
analysis = ca.analyze_trader(metrics, data.get('trades', []))

print("\n" + "="*60)
print("ANALYSIS RESULTS")
print("="*60)
print(f"\nStrategy: {analysis.get('strategy', 'N/A')}")
print(f"\nInsights:\n{analysis.get('insights', 'N/A')}")
print(f"\nRisk Assessment: {analysis.get('risk_assessment', 'N/A')}")
if analysis.get('full_analysis'):
    print(f"\nFull Analysis:\n{analysis.get('full_analysis')}")

