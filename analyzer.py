#!/usr/bin/env python3
"""
Main CLI tool for analyzing Polymarket traders
"""
import argparse
import json
import sys
import logging
from typing import List
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from dotenv import load_dotenv
import os

from polymarket_client import PolymarketClient, fetch_trader_data
from profitability_analyzer import ProfitabilityAnalyzer
from cursor_agent_analyzer import CursorAgentAnalyzer
from cache_manager import CacheManager
from export_manager import ExportManager
from logger_config import setup_logger

# Load environment variables
load_dotenv()

console = Console()
logger = setup_logger()


def display_results(ranked_traders: List[dict], llm_analyses: dict = None):
    """Display analysis results in a formatted table"""
    
    # Create main table
    table = Table(title="Top Profitable Polymarket Traders", show_header=True, header_style="bold magenta")
    table.add_column("Rank", style="cyan", width=6)
    table.add_column("Address", style="green", width=20)
    table.add_column("Total PnL", justify="right", style="yellow", width=15)
    table.add_column("ROI %", justify="right", style="yellow", width=10)
    table.add_column("Win Rate %", justify="right", width=12)
    table.add_column("Sharpe", justify="right", width=10)
    table.add_column("Trades", justify="right", width=8)
    table.add_column("Volume", justify="right", style="blue", width=15)
    
    for trader in ranked_traders:
        rank = trader.get('rank', 'N/A')
        address = trader.get('address', 'Unknown')[:18] + '...' if len(trader.get('address', '')) > 18 else trader.get('address', 'Unknown')
        pnl = trader.get('total_pnl', 0)
        roi = trader.get('roi', 0)
        win_rate = trader.get('win_rate', 0)
        sharpe = trader.get('sharpe_ratio', 0)
        trades = trader.get('total_trades', 0)
        volume = trader.get('total_volume', 0)
        
        # Color code PnL
        pnl_style = "green" if pnl > 0 else "red" if pnl < 0 else "white"
        
        table.add_row(
            str(rank),
            address,
            f"${pnl:,.2f}",
            f"{roi:.2f}%",
            f"{win_rate:.1f}%",
            f"{sharpe:.2f}",
            str(trades),
            f"${volume:,.2f}"
        )
    
    console.print(table)
    
    # Display LLM insights if available
    if llm_analyses:
        console.print("\n")
        for i, trader in enumerate(ranked_traders[:5], 1):  # Top 5 only
            address = trader.get('address', 'Unknown')
            analysis = llm_analyses.get(address, {})
            
            if analysis and analysis.get('insights') != "N/A":
                insights = analysis.get('insights', 'No insights available')
                strategy = analysis.get('strategy', 'N/A')
                
                panel_content = f"[bold]Strategy:[/bold] {strategy}\n\n[bold]Insights:[/bold]\n{insights}"
                console.print(Panel(
                    panel_content,
                    title=f"Trader #{i}: {address[:20]}...",
                    border_style="blue"
                ))
                console.print()


def main():
    parser = argparse.ArgumentParser(
        description="Analyze profitable Polymarket traders using Cursor Agent API",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--top',
        type=int,
        default=10,
        help='Number of top traders to analyze (default: 10)'
    )
    parser.add_argument(
        '--traders',
        type=str,
        help='Comma-separated list of specific trader addresses to analyze'
    )
    parser.add_argument(
        '--no-llm',
        action='store_true',
        help='Skip LLM analysis, only show metrics'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Save results to JSON file'
    )
    parser.add_argument(
        '--api-url',
        type=str,
        default=os.getenv('POLYMARKET_API_URL', 'https://api.polymarket.com'),
        help='Polymarket API URL'
    )
    parser.add_argument(
        '--cache-ttl',
        type=int,
        default=int(os.getenv('CACHE_TTL_HOURS', '1')),
        help='Cache TTL in hours (default: 1)'
    )
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Disable caching'
    )
    parser.add_argument(
        '--export-format',
        type=str,
        choices=['json', 'csv', 'excel', 'all'],
        help='Export format (json, csv, excel, or all)'
    )
    parser.add_argument(
        '--log-level',
        type=str,
        default=os.getenv('LOG_LEVEL', 'INFO'),
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    # Update logger level
    logger.setLevel(getattr(logging, args.log_level.upper()))
    
    console.print("[bold blue]Polymarket Trader Analyzer[/bold blue]\n")
    logger.info("Starting Polymarket Trader Analyzer")
    
    # Initialize components
    client = PolymarketClient(api_url=args.api_url)
    analyzer = ProfitabilityAnalyzer()
    
    # Initialize Cursor Agent API analyzer
    llm_analyzer = None
    if not args.no_llm:
        try:
            # Use Cursor Agent API
            api_key = os.getenv('CURSOR_API_KEY')
            llm_analyzer = CursorAgentAnalyzer(api_key=api_key)
            console.print(f"[yellow]Using Cursor Agent API for analysis[/yellow]")
        except (ImportError, ValueError) as e:
            console.print(f"[red]Error initializing Cursor Agent analyzer: {e}[/red]")
            console.print("[yellow]Make sure CURSOR_API_KEY is set in your environment[/yellow]")
            console.print("[yellow]Continuing without LLM analysis...[/yellow]\n")
            llm_analyzer = None
    
    cache_manager = None if args.no_cache else CacheManager(ttl_hours=args.cache_ttl)
    export_manager = ExportManager()
    
    if cache_manager:
        cache_stats = cache_manager.get_cache_stats()
        logger.info(f"Cache initialized: {cache_stats['total_entries']} entries, "
                   f"{cache_stats['total_size_mb']:.2f} MB")
    
    # Check Cursor Agent API availability if using LLM
    if llm_analyzer:
        if not llm_analyzer.check_model_available():
            console.print("[red]Warning: Cursor Agent API not available. Continuing without LLM analysis.[/red]")
            console.print("[yellow]Make sure CURSOR_API_KEY is set correctly[/yellow]\n")
            llm_analyzer = None
    
    # Get trader addresses
    trader_addresses = []
    
    if args.traders:
        # Use specified traders
        trader_addresses = [addr.strip() for addr in args.traders.split(',')]
        console.print(f"[green]Analyzing {len(trader_addresses)} specified traders...[/green]\n")
    else:
        # Try to get top traders from API
        console.print(f"[yellow]Fetching top {args.top} traders from Polymarket...[/yellow]")
        trader_addresses = client.get_top_traders(limit=args.top)
        
        if not trader_addresses:
            console.print("[red]Could not fetch top traders from API.[/red]")
            console.print("[yellow]Please provide trader addresses using --traders option[/yellow]")
            console.print("[yellow]Example: python analyzer.py --traders 0x123...,0x456...[/yellow]")
            sys.exit(1)
    
    # Fetch and analyze data
    all_metrics = []
    llm_analyses = {}
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Analyzing traders...", total=len(trader_addresses))
        
        for address in trader_addresses:
            # Fetch trader data (with caching)
            trader_data = fetch_trader_data(client, address, cache_manager=cache_manager)
            
            # If API failed, try to load from file if exists
            if not trader_data.get('trades') and trader_data.get('total_trades', 0) == 0:
                import json
                from pathlib import Path
                data_file = Path(f"trader_data/trader_{address}.json")
                if data_file.exists():
                    try:
                        file_data = json.load(open(data_file))
                        if 'metrics' in file_data:
                            trader_data = file_data
                            console.print(f"[yellow]Loaded trader data from file for {address[:20]}...[/yellow]")
                    except:
                        pass
            
            # Calculate metrics
            metrics = analyzer.calculate_metrics(trader_data)
            all_metrics.append(metrics)
            logger.debug(f"Calculated metrics for {address[:10]}...: "
                        f"PnL=${metrics.get('total_pnl', 0):,.2f}, "
                        f"ROI={metrics.get('roi', 0):.2f}%")
            
            # LLM analysis
            if llm_analyzer:
                llm_analysis = llm_analyzer.analyze_trader(
                    metrics,
                    trades=trader_data.get('trades', [])
                )
                llm_analyses[address] = llm_analysis
            
            progress.update(task, advance=1)
    
    # Rank traders
    ranked_traders = analyzer.rank_traders(all_metrics, sort_by='total_pnl')
    ranked_traders = ranked_traders[:args.top]  # Limit to requested number
    
    # Cross-trader LLM analysis
    cross_analysis = None
    if llm_analyzer and len(ranked_traders) > 1:
        console.print("\n[yellow]Performing cross-trader pattern analysis...[/yellow]")
        cross_analysis = llm_analyzer.analyze_multiple_traders(ranked_traders)
        
        if cross_analysis:
            console.print("\n")
            console.print(Panel(
                f"[bold]Common Patterns:[/bold]\n{cross_analysis.get('common_patterns', 'N/A')}\n\n"
                f"[bold]Success Factors:[/bold]\n{cross_analysis.get('success_factors', 'N/A')}\n\n"
                f"[bold]Recommendations:[/bold]\n{cross_analysis.get('recommendations', 'N/A')}",
                title="Cross-Trader Analysis",
                border_style="green"
            ))
    
    # Display results
    console.print("\n")
    display_results(ranked_traders, llm_analyses)
    
    # Export results
    if args.output or args.export_format:
        if args.export_format == 'all':
            # Export in all formats
            exported = export_manager.export_all(
                ranked_traders,
                llm_analyses,
                cross_analysis,
                base_filename=args.output or None
            )
            console.print("\n[green]Results exported to:[/green]")
            for fmt, path in exported.items():
                console.print(f"  [{fmt.upper()}]: {path}")
        elif args.export_format == 'csv':
            csv_path = args.output or f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            export_manager.export_csv(ranked_traders, csv_path)
            console.print(f"\n[green]Results saved to {csv_path}[/green]")
        elif args.export_format == 'excel':
            excel_path = args.output or f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            export_manager.export_excel(ranked_traders, llm_analyses, excel_path)
            console.print(f"\n[green]Results saved to {excel_path}[/green]")
        else:
            # Default JSON export
            output_path = args.output or f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            output_data = {
                'ranked_traders': ranked_traders,
                'llm_analyses': llm_analyses,
                'cross_analysis': cross_analysis,
                'generated_at': datetime.now().isoformat()
            }
            export_manager.export_json(output_data, output_path)
            console.print(f"\n[green]Results saved to {output_path}[/green]")
        
        logger.info(f"Results exported to {args.output or args.export_format}")
    
    console.print("\n[bold green]Analysis complete![/bold green]")
    logger.info("Analysis completed successfully")


if __name__ == "__main__":
    main()



