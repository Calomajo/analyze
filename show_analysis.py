from profitability_analyzer import ProfitabilityAnalyzer
import json

data = json.load(open('trader_data/trader_0x2005d16a84ceefa912d4e380cd32e7ff827875ea.json'))
analyzer = ProfitabilityAnalyzer()
metrics = analyzer.calculate_metrics(data)

print('='*70)
print('WALLET ANALYSIS: 0x2005d16a84ceefa912d4e380cd32e7ff827875ea')
print('='*70)
print(f'Total PnL: ${metrics["total_pnl"]:,.2f}')
print(f'ROI: {metrics["roi"]:.2f}%')
print(f'Win Rate: {metrics["win_rate"]:.1f}%')
print(f'Total Trades: {metrics["total_trades"]}')
print(f'Total Volume: ${metrics.get("total_volume", 0):,.2f}')
print(f'Sharpe Ratio: {metrics.get("sharpe_ratio", 0):.2f}')
print(f'Largest Win: ${metrics.get("largest_win", 0):,.2f}')
print(f'Largest Loss: ${metrics.get("largest_loss", 0):,.2f}')
print('='*70)

