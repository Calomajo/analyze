"""
Cursor Agent API integration for advanced trader analysis
Uses Cursor Agent API to create agents that perform analysis
Workaround: Writes data to files, then has agent analyze them
"""
import os
import time
import json
import tempfile
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
import requests


class CursorAgentAnalyzer:
    """Uses Cursor Agent API to create agents that analyze trader patterns"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.cursor.com",
                 data_dir: Optional[str] = None):
        """
        Initialize Cursor Agent Analyzer
        
        Args:
            api_key: Cursor Agent API key (defaults to CURSOR_API_KEY env var)
            base_url: API base URL (default: https://api.cursor.com)
            data_dir: Directory to store trader data files (default: ./trader_data)
        """
        self.api_key = api_key or os.getenv('CURSOR_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "Cursor API key not found. Set CURSOR_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.base_url = base_url
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        # Set up data directory for storing trader data files
        self.data_dir = Path(data_dir or os.getenv('TRADER_DATA_DIR', './trader_data'))
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize as git repo if not already
        self._init_git_repo()
    
    def _init_git_repo(self):
        """Initialize the data directory as a git repository if needed"""
        try:
            # Check if already a git repo
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.data_dir,
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                # Not a git repo, initialize it
                subprocess.run(['git', 'init'], cwd=self.data_dir, check=True)
                # Create .gitignore
                gitignore = self.data_dir / '.gitignore'
                if not gitignore.exists():
                    gitignore.write_text('*.pyc\n__pycache__/\n*.log\n')
                # Initial commit
                subprocess.run(['git', 'add', '.'], cwd=self.data_dir, check=True)
                subprocess.run(['git', 'commit', '-m', 'Initial commit'], 
                             cwd=self.data_dir, check=True, 
                             env={**os.environ, 'GIT_AUTHOR_NAME': 'Trader Analyzer', 
                                  'GIT_AUTHOR_EMAIL': 'analyzer@local'},
                             capture_output=True)
        except Exception as e:
            print(f"Warning: Could not initialize git repo: {e}")
            print("Agent API may require a GitHub repository URL")
    
    def _write_trader_data_file(self, metrics: Dict, trades: List[Dict], analysis_id: str) -> Path:
        """Write trader data to a JSON file for agent analysis"""
        data_file = self.data_dir / f"trader_{analysis_id}.json"
        
        trader_data = {
            "metrics": metrics,
            "trades": trades[:20] if trades else [],  # Limit to recent trades
            "analysis_id": analysis_id,
            "timestamp": time.time()
        }
        
        with open(data_file, 'w') as f:
            json.dump(trader_data, f, indent=2)
        
        # Commit the file
        try:
            subprocess.run(['git', 'add', str(data_file)], cwd=self.data_dir, check=True, capture_output=True)
            subprocess.run(['git', 'commit', '-m', f'Add trader data: {analysis_id}'], 
                         cwd=self.data_dir, check=True,
                         env={**os.environ, 'GIT_AUTHOR_NAME': 'Trader Analyzer', 
                              'GIT_AUTHOR_EMAIL': 'analyzer@local'},
                         capture_output=True)
        except Exception as e:
            print(f"Warning: Could not commit file: {e}")
        
        return data_file
    
    def _write_analysis_prompt_file(self, prompt: str, analysis_id: str) -> Path:
        """Write analysis prompt to a file"""
        prompt_file = self.data_dir / f"analysis_prompt_{analysis_id}.md"
        prompt_file.write_text(f"# Trader Analysis Request\n\n{prompt}\n")
        
        # Commit the prompt file
        try:
            subprocess.run(['git', 'add', str(prompt_file)], cwd=self.data_dir, check=True, capture_output=True)
            subprocess.run(['git', 'commit', '-m', f'Add analysis prompt: {analysis_id}'], 
                         cwd=self.data_dir, check=True,
                         env={**os.environ, 'GIT_AUTHOR_NAME': 'Trader Analyzer', 
                              'GIT_AUTHOR_EMAIL': 'analyzer@local'},
                         capture_output=True)
        except Exception as e:
            print(f"Warning: Could not commit prompt file: {e}")
        
        return prompt_file
    
    def _read_analysis_result(self, analysis_id: str) -> Optional[str]:
        """Read analysis result from agent output file"""
        result_file = self.data_dir / f"analysis_result_{analysis_id}.md"
        if result_file.exists():
            return result_file.read_text()
        return None
    
    def check_model_available(self) -> bool:
        """Check if the Cursor Agent API is accessible"""
        try:
            # Try to list agents to verify API access
            response = requests.get(
                f"{self.base_url}/v0/agents",
                headers=self.headers,
                timeout=10
            )
            # 200 means we can access the API, 401/403 means auth issue
            return response.status_code in [200, 404]  # 404 might mean no agents yet, but API works
        except Exception as e:
            print(f"Error checking Cursor Agent API: {e}")
            return False
    
    def _create_agent_for_analysis(self, prompt: str, analysis_id: str, 
                                     data_file: Optional[Path] = None) -> Optional[str]:
        """
        Create an agent to perform analysis on trader data files
        
        Args:
            prompt: The analysis prompt
            analysis_id: Unique ID for this analysis
            data_file: Path to the trader data file (already written)
            
        Returns:
            Agent ID if successful, None otherwise
        """
        try:
            # Create an agent with the analysis task
            create_url = f"{self.base_url}/v0/agents"
            
            # Get repository from env, git remote, or try to detect
            repo_url = os.getenv('CURSOR_REPOSITORY_URL')
            
            # If not set, try to get from git remote
            if not repo_url:
                try:
                    result = subprocess.run(
                        ['git', 'remote', 'get-url', 'origin'],
                        cwd=self.data_dir,
                        capture_output=True,
                        text=True
                    )
                    if result.returncode == 0:
                        repo_url = result.stdout.strip()
                        # Convert SSH URL to HTTPS if needed
                        if repo_url.startswith('git@'):
                            repo_url = repo_url.replace('git@github.com:', 'https://github.com/').replace('.git', '')
                        elif repo_url.endswith('.git'):
                            repo_url = repo_url[:-4]
                except:
                    pass
            
            # Enhanced prompt that references the data file
            enhanced_prompt = f"""{prompt}

The trader data has been saved to: {data_file.name if data_file else 'trader data files'}
Please analyze the data and write your analysis to: analysis_result_{analysis_id}.md

Your analysis should include:
1. Key insights about trading performance
2. Likely trading strategy
3. Risk assessment
4. Strengths and weaknesses
5. Recommendations

Format your analysis in the result file."""
            
            # Format: prompt should be an object with text
            payload = {
                "prompt": {
                    "text": enhanced_prompt
                }
            }
            
            # Repository is required - try to detect or use default
            if not repo_url:
                # Try trader_data directory first
                try:
                    result = subprocess.run(
                        ['git', 'remote', 'get-url', 'origin'],
                        cwd=self.data_dir,
                        capture_output=True,
                        text=True
                    )
                    if result.returncode == 0:
                        repo_url = result.stdout.strip()
                        if repo_url.startswith('git@'):
                            repo_url = repo_url.replace('git@github.com:', 'https://github.com/').replace('.git', '')
                        elif repo_url.endswith('.git'):
                            repo_url = repo_url[:-4]
                except:
                    pass
            
            # If still no repo, use workspace or default
            if not repo_url:
                try:
                    workspace = Path.cwd()
                    result = subprocess.run(
                        ['git', 'remote', 'get-url', 'origin'],
                        cwd=workspace,
                        capture_output=True,
                        text=True
                    )
                    if result.returncode == 0:
                        repo_url = result.stdout.strip()
                        if repo_url.startswith('git@'):
                            repo_url = repo_url.replace('git@github.com:', 'https://github.com/').replace('.git', '')
                        elif repo_url.endswith('.git'):
                            repo_url = repo_url[:-4]
                except:
                    pass
            
            # Default to analyze repository if nothing found
            if not repo_url:
                # Try workspace first (has commits)
                try:
                    workspace = Path.cwd()
                    if (workspace / '.git').exists():
                        result = subprocess.run(
                            ['git', 'remote', 'get-url', 'origin'],
                            cwd=workspace,
                            capture_output=True,
                            text=True
                        )
                        if result.returncode == 0:
                            repo_url = result.stdout.strip()
                            if repo_url.startswith('git@'):
                                repo_url = repo_url.replace('git@github.com:', 'https://github.com/').replace('.git', '')
                            elif repo_url.endswith('.git'):
                                repo_url = repo_url[:-4]
                except:
                    pass
                
                if not repo_url:
                    repo_url = "https://github.com/Calomajo/analyze"
            
            if repo_url:
                payload["source"] = {"repository": repo_url}
                print(f"Creating agent with repository: {repo_url}")
            else:
                # Must have a repo - this will fail but at least we tried
                print("ERROR: No repository found. Please create a GitHub repository and push code to it.")
                print("The repository must exist on GitHub and have at least one commit.")
            
            response = requests.post(
                create_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200 or response.status_code == 201:
                result = response.json()
                agent_id = result.get('id') or result.get('agent_id') or result.get('data', {}).get('id')
                print(f"Created agent {agent_id} for analysis")
                return agent_id
            else:
                print(f"Failed to create agent: {response.status_code}")
                try:
                    error = response.json()
                    print(f"Error: {error}")
                    # If repository error, provide helpful message
                    if 'repository' in str(error).lower():
                        print("\nTip: Cursor Agent API requires a GitHub repository.")
                        print("Options:")
                        print("1. Push trader_data directory to GitHub and set CURSOR_REPOSITORY_URL")
                        print("2. Configure a default repository at https://cursor.com/settings")
                except:
                    print(f"Response: {response.text[:200]}")
                return None
                
        except Exception as e:
            print(f"Error creating agent: {e}")
            return None
    
    def _get_agent_status(self, agent_id: str) -> Optional[Dict]:
        """Get the status of an agent"""
        try:
            response = requests.get(
                f"{self.base_url}/v0/agents/{agent_id}",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error getting agent status: {e}")
            return None
    
    def _wait_for_agent_completion(self, agent_id: str, max_wait: int = 300) -> Optional[str]:
        """
        Wait for agent to complete and get results
        
        Args:
            agent_id: The agent ID
            max_wait: Maximum time to wait in seconds
            
        Returns:
            Analysis result text if successful
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            status = self._get_agent_status(agent_id)
            
            if not status:
                time.sleep(2)
                continue
            
            agent_status = status.get('status', '').lower()
            
            if agent_status in ['completed', 'done', 'finished']:
                # Try to get the result/output
                return status.get('output') or status.get('result') or status.get('analysis')
            elif agent_status in ['failed', 'error']:
                print(f"Agent failed: {status.get('error', 'Unknown error')}")
                return None
            
            # Still running, wait a bit
            time.sleep(3)
        
        print(f"Agent did not complete within {max_wait} seconds")
        return None
    
    def analyze_trader(self, metrics: Dict, trades: List[Dict] = None) -> Dict:
        """
        Use Cursor Agent API to analyze a single trader's performance
        
        Args:
            metrics: Dictionary with trader metrics
            trades: Optional list of trades for detailed analysis
            
        Returns:
            Dictionary with AI-generated insights
        """
        if not self.check_model_available():
            return {
                'insights': "AI analysis unavailable - Cursor Agent API not accessible",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
        
        # Prepare analysis
        analysis_id = f"trader_{metrics.get('address', 'unknown')[:10]}_{int(time.time())}"
        
        # Write trader data to file
        print(f"Writing trader data to file for agent analysis...")
        data_file = self._write_trader_data_file(metrics, trades, analysis_id)
        
        # Prepare prompt
        prompt = self._create_analysis_prompt(metrics, trades)
        prompt_file = self._write_analysis_prompt_file(prompt, analysis_id)
        
        # Create agent to analyze the files
        agent_id = self._create_agent_for_analysis(prompt, analysis_id, data_file)
        
        if not agent_id:
            return {
                'insights': "Failed to create analysis agent",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
        
        # Wait for agent to complete
        print(f"Waiting for agent {agent_id} to complete analysis...")
        analysis_text = self._wait_for_agent_completion(agent_id, max_wait=600)
        
        # Try to read result from file
        if not analysis_text:
            # Check if agent wrote result to file
            analysis_text = self._read_analysis_result(analysis_id)
        
        if not analysis_text:
            return {
                'insights': "Agent did not complete analysis or write results",
                'strategy': "N/A",
                'risk_assessment': "N/A"
            }
        
        return self._parse_analysis(analysis_text, metrics)
    
    def analyze_multiple_traders(self, ranked_traders: List[Dict]) -> Dict:
        """
        Analyze patterns across multiple top traders using Cursor Agent API
        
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

Provide a structured analysis with specific insights."""
        
        analysis_id = "cross_trader_analysis"
        agent_id = self._create_agent_for_analysis(prompt, analysis_id)
        
        if not agent_id:
            return {
                'common_patterns': "Failed to create analysis agent",
                'success_factors': "N/A",
                'recommendations': "N/A"
            }
        
        analysis_text = self._wait_for_agent_completion(agent_id)
        
        if not analysis_text:
            return {
                'common_patterns': "Agent did not complete analysis",
                'success_factors': "N/A",
                'recommendations': "N/A"
            }
        
        return {
            'common_patterns': self._extract_section(analysis_text, 'patterns'),
            'success_factors': self._extract_section(analysis_text, 'success'),
            'recommendations': self._extract_section(analysis_text, 'recommendations'),
            'full_analysis': analysis_text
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
            recent_trades = trades[:10]
            prompt += f"\n\nRecent Trades Sample:\n{json.dumps(recent_trades[:3], indent=2)}"
        
        return prompt
    
    def _parse_analysis(self, analysis_text: str, metrics: Dict) -> Dict:
        """Parse agent response into structured format"""
        return {
            'insights': self._extract_section(analysis_text, 'insights'),
            'strategy': self._extract_section(analysis_text, 'strategy'),
            'risk_assessment': self._extract_section(analysis_text, 'risk'),
            'strengths': self._extract_section(analysis_text, 'strengths'),
            'weaknesses': self._extract_section(analysis_text, 'weaknesses'),
            'full_analysis': analysis_text
        }
    
    def _extract_section(self, text: str, keyword: str) -> str:
        """Extract a section from agent response by keyword"""
        keyword_lower = keyword.lower()
        text_lower = text.lower()
        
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
                section_start = idx + len(variant)
                section_text = text[section_start:section_start+500].strip()
                section_text = section_text.split('\n\n')[0].strip()
                section_text = section_text.lstrip(':-').strip()
                return section_text[:300]
        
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

