"""
Example usage of the Polymarket Trader Analyzer
"""
from polymarket_client import PolymarketClient, fetch_trader_data
from profitability_analyzer import ProfitabilityAnalyzer
from ollama_analyzer import OllamaAnalyzer

# Example: Analyze a specific trader
def example_single_trader():
    """Example of analyzing a single trader"""
    
    # Initialize components
    client = PolymarketClient()
    analyzer = ProfitabilityAnalyzer()
    llm_analyzer = OllamaAnalyzer(model="llama3")
    
    # Replace with actual trader address
    trader_address = "0x1234567890123456789012345678901234567890"
    
    # Fetch data
    print(f"Fetching data for trader: {trader_address}")
    trader_data = fetch_trader_data(client, trader_address)
    
    # Calculate metrics
    metrics = analyzer.calculate_metrics(trader_data)
    print(f"\nMetrics:")
    print(f"Total PnL: ${metrics['total_pnl']:,.2f}")
    print(f"ROI: {metrics['roi']:.2f}%")
    print(f"Win Rate: {metrics['win_rate']:.1f}%")
    
    # LLM analysis
    print("\nPerforming LLM analysis...")
    analysis = llm_analyzer.analyze_trader(metrics, trader_data.get('trades', []))
    print(f"\nInsights: {analysis.get('insights', 'N/A')}")
    print(f"Strategy: {analysis.get('strategy', 'N/A')}")


# Example: Analyze multiple traders
def example_multiple_traders():
    """Example of analyzing multiple traders"""
    
    client = PolymarketClient()
    analyzer = ProfitabilityAnalyzer()
    
    # List of trader addresses
    trader_addresses = [
        "0x1111111111111111111111111111111111111111",
        "0x2222222222222222222222222222222222222222",
        "0x3333333333333333333333333333333333333333",
    ]
    
    all_metrics = []
    
    for address in trader_addresses:
        trader_data = fetch_trader_data(client, address)
        metrics = analyzer.calculate_metrics(trader_data)
        all_metrics.append(metrics)
    
    # Rank traders
    ranked = analyzer.rank_traders(all_metrics)
    
    print("\nRanked Traders:")
    for trader in ranked:
        print(f"Rank {trader['rank']}: {trader['address'][:20]}... - PnL: ${trader['total_pnl']:,.2f}")


if __name__ == "__main__":
    print("This is an example file. Run 'python analyzer.py' for the main tool.")
    print("\nExample usage:")
    print("  python analyzer.py --top 10")
    print("  python analyzer.py --traders 0x123...,0x456...")
    print("  python analyzer.py --top 20 --model mistral --output results.json")




