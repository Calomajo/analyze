"""
Cursor AI agent integration for advanced trader analysis
Uses Cursor API for intelligent analysis
Note: Cursor API keys may work with OpenAI-compatible endpoints
"""
import os
from typing import Dict, List, Optional
import json
import requests

try:
    from openai import OpenAI
    OPENAI_CLIENT_AVAILABLE = True
except ImportError:
    OPENAI_CLIENT_AVAILABLE = False


class CursorAnalyzer:
    """Uses Cursor Agent API to analyze trader patterns and strategies"""
    
    def __init__(self, model: str = "gpt-4o-mini", api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize Cursor Analyzer
        
        Args:
            model: Model to use (default: gpt-4o-mini)
            api_key: Cursor Agent API key (defaults to CURSOR_API_KEY env var)
            base_url: API base URL (defaults to Cursor's API endpoint)
        """
        self.model = model
        self.api_key = api_key or os.getenv('CURSOR_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "Cursor API key not found. Set CURSOR_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        # Cursor API configuration
        # Try using OpenAI client with Cursor key, or direct API calls
        self.base_url = base_url or os.getenv(
            'CURSOR_API_BASE_URL', 
            None  # Will try OpenAI endpoint if available
        )
        
        # Try using OpenAI client if available (Cursor keys may work with OpenAI)
        if OPENAI_CLIENT_AVAILABLE and not self.base_url:
            try:
                # Try OpenAI endpoint with Cursor key
                self.client = OpenAI(api_key=self.api_key, base_url="https://api.openai.com/v1")
                self.use_openai_client = True
            except:
                self.use_openai_client = False
        else:
            self.use_openai_client = False
        
        if not self.use_openai_client:
            # Fall back to direct API calls
            self.base_url = self.base_url or 'https://api.openai.com/v1'
            self.headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
    
    def check_model_available(self) -> bool:
        """Check if the Cursor/OpenAI API is accessible"""
        try:
            if self.use_openai_client:
                # Use OpenAI client
                try:
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "user", "content": "test"}],
                        max_tokens=5
                    )
                    return True
                except Exception as e:
                    print(f"OpenAI client error: {e}")
                    return False
            else:
                # Use direct API calls
                test_url = f"{self.base_url}/chat/completions"
                test_payload = {
                    "model": self.model,
                    "messages": [{"role": "user", "content": "test"}],
                    "max_tokens": 5
                }
                response = requests.post(
                    test_url,
                    headers=self.headers,
                    json=test_payload,
                    timeout=10
                )
                if response.status_code == 200:
                    return True
                else:
                    # Print more details about the error
                    print(f"API returned status {response.status_code}")
                    try:
                        error_data = response.json()
                        print(f"Error details: {error_data}")
                    except:
                        print(f"Response: {response.text[:200]}")
                    return False
        except Exception as e:
            print(f"Error checking API: {e}")
            print("Make sure CURSOR_API_KEY is set correctly")
            return False
    
    def analyze_trader(self, metrics: Dict, trades: List[Dict] = None) -> Dict:
        """
        Use Cursor AI to analyze a single trader's performance
        
        Args:
            metrics: Dictionary with trader metrics
            trades: Optional list of trades for detailed analysis
            
        Returns:
            Dictionary with AI-generated insights
        """
        if not self.check_model_available():
            return {
                'insights': "AI analysis unavailable - Cursor API not accessible",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
        
        # Prepare prompt
        prompt = self._create_analysis_prompt(metrics, trades)
        
        try:
            if self.use_openai_client:
                # Use OpenAI client
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert financial analyst specializing in prediction market trading strategies. Provide clear, actionable insights."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=1000
                )
                analysis_text = response.choices[0].message.content
            else:
                # Use direct API calls
                url = f"{self.base_url}/chat/completions"
                payload = {
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an expert financial analyst specializing in prediction market trading strategies. Provide clear, actionable insights."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
                
                response = requests.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=60
                )
                response.raise_for_status()
                
                result = response.json()
                analysis_text = result['choices'][0]['message']['content']
            
            return self._parse_analysis(analysis_text, metrics)
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            return {
                'insights': f"Analysis error: {str(e)}",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
    
    def analyze_multiple_traders(self, ranked_traders: List[Dict]) -> Dict:
        """
        Analyze patterns across multiple top traders using Cursor AI
        
        Args:
            ranked_traders: List of ranked trader metrics
            
        Returns:
            Dictionary with cross-trader insights
        """
        if not self.check_model_available():
            return {
                'common_patterns': "AI analysis unavailable",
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

Provide a structured analysis with specific insights. Format your response with clear sections for:
- Common Patterns
- Success Factors
- Recommendations"""

        try:
            if self.use_openai_client:
                # Use OpenAI client
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert financial analyst specializing in pattern recognition across multiple traders. Identify key insights and actionable recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=1500
                )
                analysis_text = response.choices[0].message.content
            else:
                # Use direct API calls
                url = f"{self.base_url}/chat/completions"
                payload = {
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an expert financial analyst specializing in pattern recognition across multiple traders. Identify key insights and actionable recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1500
                }
                
                response = requests.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=60
                )
                response.raise_for_status()
                
                result = response.json()
                analysis_text = result['choices'][0]['message']['content']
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
- Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}
- Max Drawdown: {metrics.get('max_drawdown', 0):.2f}%

Provide:
1. Key insights about their trading performance
2. Likely trading strategy (conservative, aggressive, momentum, mean reversion, etc.)
3. Risk assessment
4. Strengths and weaknesses
5. Recommendations for improvement

Format your response clearly with sections."""
        
        if trades and len(trades) > 0:
            recent_trades = trades[:10]  # Include last 10 trades
            prompt += f"\n\nRecent Trades Sample:\n{json.dumps(recent_trades[:3], indent=2)}"
        
        return prompt
    
    def _parse_analysis(self, analysis_text: str, metrics: Dict) -> Dict:
        """Parse AI response into structured format"""
        return {
            'insights': self._extract_section(analysis_text, 'insights'),
            'strategy': self._extract_section(analysis_text, 'strategy'),
            'risk_assessment': self._extract_section(analysis_text, 'risk'),
            'strengths': self._extract_section(analysis_text, 'strengths'),
            'weaknesses': self._extract_section(analysis_text, 'weaknesses'),
            'full_analysis': analysis_text
        }
    
    def _extract_section(self, text: str, keyword: str) -> str:
        """Extract a section from AI response by keyword"""
        keyword_lower = keyword.lower()
        text_lower = text.lower()
        
        # Try to find section headers
        keywords_variants = [
            keyword_lower,
            f"{keyword_lower}:",
            f"{keyword_lower} -",
            f"## {keyword_lower}",
            f"### {keyword_lower}",
            f"**{keyword_lower}**",
            f"*{keyword_lower}*",
        ]
        
        for variant in keywords_variants:
            idx = text_lower.find(variant)
            if idx != -1:
                # Extract text after keyword until next section or end
                section_start = idx + len(variant)
                section_text = text[section_start:section_start+500].strip()
                # Clean up - remove markdown formatting
                section_text = section_text.split('\n\n')[0].strip()
                section_text = section_text.lstrip(':-').strip()
                return section_text[:300]  # Limit length
        
        # If no section found, return a snippet
        return text[:200] if text else "N/A"
    
    def _create_cross_trader_summary(self, traders: List[Dict]) -> str:
        """Create a summary of multiple traders for analysis"""
        summary_lines = []
        for i, trader in enumerate(traders, 1):
            summary_lines.append(f"""
Trader {i}:
- Address: {trader.get('address', 'Unknown')[:20]}...
- PnL: ${trader.get('total_pnl', 0):,.2f}
- ROI: {trader.get('roi', 0):.2f}%
- Win Rate: {trader.get('win_rate', 0):.1f}%
- Total Trades: {trader.get('total_trades', 0)}
- Volume: ${trader.get('total_volume', 0):,.2f}
- Sharpe Ratio: {trader.get('sharpe_ratio', 0):.2f}
            """.strip())
        
        return "\n".join(summary_lines)

