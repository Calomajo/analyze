"""
Export functionality for analysis results
"""
import json
import csv
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class ExportManager:
    """Manages export of analysis results to various formats"""
    
    def __init__(self):
        pass
    
    def export_json(self, data: Dict, filepath: str):
        """
        Export data to JSON file
        
        Args:
            data: Data dictionary to export
            filepath: Output file path
        """
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def export_csv(self, ranked_traders: List[Dict], filepath: str):
        """
        Export trader rankings to CSV file
        
        Args:
            ranked_traders: List of trader metric dictionaries
            filepath: Output file path
        """
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Flatten data for CSV
        rows = []
        for trader in ranked_traders:
            row = {
                'rank': trader.get('rank', 'N/A'),
                'address': trader.get('address', ''),
                'total_pnl': trader.get('total_pnl', 0),
                'roi': trader.get('roi', 0),
                'win_rate': trader.get('win_rate', 0),
                'total_trades': trader.get('total_trades', 0),
                'total_volume': trader.get('total_volume', 0),
                'winning_trades': trader.get('winning_trades', 0),
                'losing_trades': trader.get('losing_trades', 0),
                'sharpe_ratio': trader.get('sharpe_ratio', 0),
                'max_drawdown': trader.get('max_drawdown', 0),
                'avg_return': trader.get('avg_return', 0),
                'volatility': trader.get('volatility', 0),
                'largest_win': trader.get('largest_win', 0),
                'largest_loss': trader.get('largest_loss', 0),
            }
            rows.append(row)
        
        if PANDAS_AVAILABLE:
            df = pd.DataFrame(rows)
            df.to_csv(output_path, index=False)
        else:
            # Fallback to standard CSV writer
            if not rows:
                return
            with open(output_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
    
    def export_excel(
        self, 
        ranked_traders: List[Dict], 
        llm_analyses: Optional[Dict] = None,
        filepath: str = None
    ):
        """
        Export to Excel with multiple sheets
        
        Args:
            ranked_traders: List of trader metrics
            llm_analyses: Optional dictionary of LLM analyses
            filepath: Output file path
        """
        if not PANDAS_AVAILABLE:
            raise ImportError("pandas is required for Excel export")
        
        try:
            output_path = Path(filepath or f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Sheet 1: Trader Rankings
                trader_data = []
                for trader in ranked_traders:
                    trader_data.append({
                        'Rank': trader.get('rank', 'N/A'),
                        'Address': trader.get('address', ''),
                        'Total PnL': trader.get('total_pnl', 0),
                        'ROI (%)': trader.get('roi', 0),
                        'Win Rate (%)': trader.get('win_rate', 0),
                        'Total Trades': trader.get('total_trades', 0),
                        'Total Volume': trader.get('total_volume', 0),
                        'Winning Trades': trader.get('winning_trades', 0),
                        'Losing Trades': trader.get('losing_trades', 0),
                        'Sharpe Ratio': trader.get('sharpe_ratio', 0),
                        'Max Drawdown (%)': trader.get('max_drawdown', 0),
                        'Avg Return (%)': trader.get('avg_return', 0),
                        'Volatility (%)': trader.get('volatility', 0),
                        'Largest Win': trader.get('largest_win', 0),
                        'Largest Loss': trader.get('largest_loss', 0),
                    })
                
                df_traders = pd.DataFrame(trader_data)
                df_traders.to_excel(writer, sheet_name='Trader Rankings', index=False)
                
                # Sheet 2: LLM Insights (if available)
                if llm_analyses:
                    insights_data = []
                    for address, analysis in llm_analyses.items():
                        insights_data.append({
                            'Address': address,
                            'Strategy': analysis.get('strategy', 'N/A'),
                            'Insights': analysis.get('insights', 'N/A'),
                            'Risk Assessment': analysis.get('risk_assessment', 'N/A'),
                            'Strengths': analysis.get('strengths', 'N/A'),
                            'Weaknesses': analysis.get('weaknesses', 'N/A'),
                        })
                    
                    df_insights = pd.DataFrame(insights_data)
                    df_insights.to_excel(writer, sheet_name='LLM Insights', index=False)
            
            return str(output_path)
        except ImportError:
            raise ImportError(
                "openpyxl is required for Excel export. Install it with: pip install openpyxl"
            )
    
    def export_all(
        self,
        ranked_traders: List[Dict],
        llm_analyses: Optional[Dict] = None,
        cross_analysis: Optional[Dict] = None,
        base_filename: str = None
    ) -> Dict[str, str]:
        """
        Export all data in multiple formats
        
        Args:
            ranked_traders: List of trader metrics
            llm_analyses: Optional LLM analyses
            cross_analysis: Optional cross-trader analysis
            base_filename: Base filename (without extension)
            
        Returns:
            Dictionary mapping format to filepath
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base = base_filename or f"polymarket_analysis_{timestamp}"
        
        exported_files = {}
        
        # Export JSON
        json_data = {
            'ranked_traders': ranked_traders,
            'llm_analyses': llm_analyses or {},
            'cross_analysis': cross_analysis,
            'exported_at': datetime.now().isoformat()
        }
        json_path = f"{base}.json"
        self.export_json(json_data, json_path)
        exported_files['json'] = json_path
        
        # Export CSV
        csv_path = f"{base}.csv"
        self.export_csv(ranked_traders, csv_path)
        exported_files['csv'] = csv_path
        
        # Export Excel (if openpyxl available)
        try:
            excel_path = f"{base}.xlsx"
            self.export_excel(ranked_traders, llm_analyses, excel_path)
            exported_files['excel'] = excel_path
        except ImportError:
            pass
        
        return exported_files

