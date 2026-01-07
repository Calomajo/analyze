"""
Ollama LLM integration for advanced trader analysis
"""
import ollama
from typing import Dict, List, Optional
import json


class OllamaAnalyzer:
    """Uses Ollama LLM to analyze trader patterns and strategies"""
    
    def __init__(self, model: str = "llama3"):
        self.model = model
        self.client = ollama.Client()
    
    def check_model_available(self) -> bool:
        """Check if the specified model is available"""
        try:
            response = self.client.list()
            # Ollama returns a ListResponse object with a 'models' attribute
            # Each model has a 'model' attribute (not 'name')
            if hasattr(response, 'models'):
                model_list = response.models
            elif isinstance(response, dict) and 'models' in response:
                model_list = response['models']
            elif isinstance(response, list):
                model_list = response
            else:
                return False
            
            # Extract model names
            model_names = []
            for m in model_list:
                if hasattr(m, 'model'):
                    name = m.model
                elif isinstance(m, dict):
                    name = m.get('model', m.get('name', ''))
                elif isinstance(m, str):
                    name = m
                else:
                    continue
                if name:
                    model_names.append(name)
            
            # Check if our model is in the list (partial match, e.g., "llama3" matches "llama3.2:latest")
            return any(self.model in name for name in model_names)
        except Exception as e:
            print(f"Error checking Ollama models: {e}")
            print("Make sure Ollama is running: ollama serve")
            return False
    
    def analyze_trader(self, metrics: Dict, trades: List[Dict] = None) -> Dict:
        """
        Use LLM to analyze a single trader's performance
        
        Args:
            metrics: Dictionary with trader metrics
            trades: Optional list of trades for detailed analysis
            
        Returns:
            Dictionary with LLM-generated insights
        """
        if not self.check_model_available():
            return {
                'insights': "LLM analysis unavailable - Ollama not running or model not found",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
        
        # Prepare prompt
        prompt = self._create_analysis_prompt(metrics, trades)
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={
                    'temperature': 0.7,
                    'top_p': 0.9,
                }
            )
            
            analysis_text = response.get('response', '')
            return self._parse_analysis(analysis_text, metrics)
        except Exception as e:
            print(f"Error in LLM analysis: {e}")
            return {
                'insights': f"Analysis error: {str(e)}",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
    
    def analyze_multiple_traders(self, ranked_traders: List[Dict]) -> Dict:
        """
        Analyze patterns across multiple top traders
        
        Args:
            ranked_traders: List of ranked trader metrics
            
        Returns:
            Dictionary with cross-trader insights
        """
        if not self.check_model_available():
            return {
                'common_patterns': "LLM analysis unavailable",
                'success_factors': "N/A",
                'recommendations': "N/A"
            }
        
        # Prepare summary of top traders
        top_5 = ranked_traders[:5]
        summary = self._create_cross_trader_summary(top_5)
        
        prompt = f"""Analyze the following top 5 profitable Polymarket traders and identify:
1. Common patterns in their trading behavior
2. Key success factors
3. Risk management strategies
4. Recommendations for other traders

Trader Data:
{summary}

Provide a structured analysis with specific insights."""

        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={
                    'temperature': 0.7,
                }
            )
            
            analysis_text = response.get('response', '')
            return {
                'common_patterns': self._extract_section(analysis_text, 'patterns'),
                'success_factors': self._extract_section(analysis_text, 'success'),
                'recommendations': self._extract_section(analysis_text, 'recommendations'),
                'full_analysis': analysis_text
            }
        except Exception as e:
            print(f"Error in cross-trader analysis: {e}")
            return {
                'common_patterns': f"Analysis error: {str(e)}",
                'success_factors': "N/A",
                'recommendations': "N/A"
            }
    
    def _create_analysis_prompt(self, metrics: Dict, trades: List[Dict] = None) -> str:
        """Create a prompt for analyzing a single trader"""
        prompt = f"""Analyze this Polymarket trader's performance and provide insights:

Trader Metrics:
- Total PnL: ${metrics.get('total_pnl', 0):,.2f}
- ROI: {metrics.get('roi', 0):.2f}%
- Win Rate: {metrics.get('win_rate', 0):.1f}%
- Total Trades: {metrics.get('total_trades', 0)}
- Total Volume: ${metrics.get('total_volume', 0):,.2f}
- Winning Trades: {metrics.get('winning_trades', 0)}
- Losing Trades: {metrics.get('losing_trades', 0)}
- Largest Win: ${metrics.get('largest_win', 0):,.2f}
- Largest Loss: ${metrics.get('largest_loss', 0):,.2f}

Provide:
1. Key insights about their trading performance
2. Likely trading strategy (conservative, aggressive, etc.)
3. Risk assessment
4. Strengths and weaknesses
5. Recommendations for improvement

Format your response clearly with sections."""
        
        if trades and len(trades) > 0:
            recent_trades = trades[:10]  # Include last 10 trades
            prompt += f"\n\nRecent Trades Sample:\n{json.dumps(recent_trades[:3], indent=2)}"
        
        return prompt
    
    def _parse_analysis(self, analysis_text: str, metrics: Dict) -> Dict:
        """Parse LLM response into structured format"""
        return {
            'insights': self._extract_section(analysis_text, 'insights'),
            'strategy': self._extract_section(analysis_text, 'strategy'),
            'risk_assessment': self._extract_section(analysis_text, 'risk'),
            'strengths': self._extract_section(analysis_text, 'strengths'),
            'weaknesses': self._extract_section(analysis_text, 'weaknesses'),
            'full_analysis': analysis_text
        }
    
    def _extract_section(self, text: str, keyword: str) -> str:
        """Extract a section from LLM response by keyword"""
        keyword_lower = keyword.lower()
        text_lower = text.lower()
        
        # Try to find section headers
        keywords_variants = [
            keyword_lower,
            f"{keyword_lower}:",
            f"{keyword_lower} -",
            f"## {keyword_lower}",
            f"### {keyword_lower}",
        ]
        
        for variant in keywords_variants:
            idx = text_lower.find(variant)
            if idx != -1:
                # Extract text after keyword until next section or end
                section_start = idx + len(variant)
                section_text = text[section_start:section_start+500].strip()
                # Clean up
                section_text = section_text.split('\n\n')[0].strip()
                return section_text[:300]  # Limit length
        
        # If no section found, return a snippet
        return text[:200] if text else "N/A"
    
    def _create_cross_trader_summary(self, traders: List[Dict]) -> str:
        """Create a summary of multiple traders for analysis"""
        summary_lines = []
        for i, trader in enumerate(traders, 1):
            summary_lines.append(f"""
Trader {i}:
- PnL: ${trader.get('total_pnl', 0):,.2f}
- ROI: {trader.get('roi', 0):.2f}%
- Win Rate: {trader.get('win_rate', 0):.1f}%
- Total Trades: {trader.get('total_trades', 0)}
- Volume: ${trader.get('total_volume', 0):,.2f}
            """.strip())
        
        return "\n".join(summary_lines)

