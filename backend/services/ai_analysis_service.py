"""AI-powered analysis service using OpenAI Agents SDK with OpenRouter."""

import json
import re
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from loguru import logger
from dotenv import load_dotenv

from agents import Agent, WebSearchTool, set_default_openai_client, set_tracing_disabled
from agents.run import get_default_agent_runner

from core.types import ParameterResult, Evidence
from backend.utils.parameter_registry import get_parameter_names_for_prompt, AVAILABLE_PARAMETERS

# Load environment variables from .env file with override=True
# This ensures .env values override any existing environment variables
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)


class AIAnalysisService:
    """Service for analyzing tickers using OpenAI Agents SDK with web search via OpenRouter."""

    def __init__(self, model: str = "openai/gpt-4o", timeout: int = 120, api_base: str = None, api_key: str = None):
        """
        Initialize the AI analysis service.
        
        Args:
            model: Model to use (default: "openai/gpt-4o" for OpenRouter format)
            timeout: Timeout for agent execution in seconds (default: 120)
            api_base: API base URL (default: OpenRouter endpoint)
            api_key: API key (default: from OPENROUTER_API_KEY env var)
        """
        self.model = model
        self.timeout = timeout
        
        # Use OpenRouter API key and base URL
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.api_base = api_base or os.getenv("OPENROUTER_API_BASE", "https://openrouter.ai/api/v1")
        
        if not self.api_key:
            logger.warning("OPENROUTER_API_KEY not set - AI analysis will fail")
        
        # Disable tracing to avoid errors with OpenRouter API key
        # Tracing tries to send data to OpenAI's tracing endpoint, which doesn't work with OpenRouter keys
        set_tracing_disabled(True)
        
        # Always set environment variables for OpenRouter (required for agents SDK)
        # The agents SDK checks these environment variables even if we set a default client
        os.environ["OPENAI_API_KEY"] = self.api_key
        os.environ["OPENAI_BASE_URL"] = self.api_base
        
        # Configure OpenAI client for OpenRouter
        # Use the agents SDK's set_default_openai_client function
        try:
            from openai import AsyncOpenAI
            
            # Create OpenAI client configured for OpenRouter
            openrouter_client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self.api_base
            )
            
            # Set this as the default client for the agents SDK
            set_default_openai_client(openrouter_client)
            
            logger.debug(f"Configured OpenAI client for OpenRouter at {self.api_base}")
        except ImportError:
            logger.warning("OpenAI package not available, using environment variables only")
        except Exception as e:
            logger.error(f"Failed to configure OpenAI client: {e}, using environment variables only")
        
        # Initialize agent with web search capability
        # The Agent will use the default OpenAI client configured via set_default_openai_client()
        self.agent = Agent(
            name="Equity Research Analyst",
            instructions=(
                "You are a professional equity research analyst specializing in the Indian stock market. "
                "You analyze companies based on multiple parameters and provide structured analysis with "
                "evidence-based reasoning. You have access to web search tools to find recent, reliable "
                "information from credible financial sources."
            ),
            model=self.model,
            tools=[WebSearchTool()],
        )
        
        # Get the default agent runner for executing the agent
        self.runner = get_default_agent_runner()
        
        logger.info(f"Initialized AIAnalysisService with model={model}, api_base={self.api_base}, timeout={timeout}")

    def _build_prompt(self, ticker: str, selected_parameter_ids: List[str]) -> str:
        """
        Build the analysis prompt with selected parameters.
        
        Args:
            ticker: Stock ticker symbol
            selected_parameter_ids: List of parameter IDs to analyze
            
        Returns:
            Formatted prompt string
        """
        # Get parameter names and descriptions
        param_mapping = get_parameter_names_for_prompt(selected_parameter_ids)
        param_descriptions = []
        
        for param_id in selected_parameter_ids:
            param_info = next((p for p in AVAILABLE_PARAMETERS if p["id"] == param_id), None)
            if param_info:
                description = param_info['description']
                scoring_guidance = param_info.get('scoring_guidance', {})
                
                # Build parameter description with scoring guidance
                param_text = f"{len(param_descriptions) + 1}. **{param_info['name']}** – {description}"
                
                # Add scoring guidance if available
                if scoring_guidance:
                    param_text += "\n   - Score +1: " + scoring_guidance.get('+1', 'Positive/Bullish')
                    param_text += "\n   - Score 0: " + scoring_guidance.get('0', 'Neutral/No signal')
                    param_text += "\n   - Score -1: " + scoring_guidance.get('-1', 'Negative/Bearish')
                
                param_descriptions.append(param_text)
        
        parameters_list = "\n".join(param_descriptions)
        
        # Build example JSON structure with actual parameter names
        example_params = {}
        for param_name in param_mapping.values():
            example_params[param_name] = {
                "score": "(+1 | 0 | -1)",
                "reason": "<2-3 sentence explanation with evidence>"
            }
        example_json = json.dumps({
            "ticker": ticker,
            "analysis_date": "YYYY-MM-DD",
            "parameters": example_params,
            "overall_summary": "1 short paragraph summarizing the company's overall outlook based on above parameters."
        }, indent=2)
        
        prompt = f"""You are a professional equity research analyst specializing in the Indian stock market.

Your task is to analyze the company **{ticker}** (for example: INDIGO) based on the parameters listed below.

You have access to real-time web search or research tools. Use them to identify *recent*, *reliable*, and *relevant* information from credible financial or business sources. For each parameter:

1. Summarize your reasoning in 2–3 short sentences citing key evidence (news headline, date, or event).

2. Give a **decision score** as follows:
   - **+1** → Positive / Bullish / Favorable development
   - **0** → Neutral / No significant change or insufficient information
   - **-1** → Negative / Bearish / Adverse development

---

### PARAMETERS TO ANALYZE

{parameters_list}

---

### OUTPUT FORMAT

Return your answer as valid JSON in this exact structure:

{example_json}

Note: Include ALL parameters listed above in the "parameters" object. Use the exact parameter names from the list above.

---

### INSTRUCTIONS

- Keep explanations concise, factual, and evidence-based.
- Cite sources when possible (headline or outlet + date).
- Do not include unrelated data or generic background about the company.
- Always ensure JSON is valid and parsable.
- Use the web search tool to gather current information about {ticker} for each parameter.
- Focus on recent developments (last 30-60 days) relevant to Indian stock market context.
"""
        return prompt

    def _extract_json_from_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Extract JSON from response, handling markdown code blocks.
        
        Args:
            response_text: Raw response text from agent
            
        Returns:
            Parsed JSON dictionary or None if extraction fails
        """
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try without markdown wrapper
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                json_str = response_text
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from response: {e}")
            logger.debug(f"Response text: {response_text[:500]}")
            return None

    def _convert_to_parameter_results(
        self, ai_response: Dict[str, Any], selected_parameter_ids: List[str]
    ) -> Tuple[Dict[str, ParameterResult], str]:
        """
        Convert AI JSON response to ParameterResult objects.
        
        Args:
            ai_response: Parsed JSON response from AI agent
            selected_parameter_ids: List of parameter IDs that were analyzed
            
        Returns:
            Tuple of (parameter_results_dict, overall_summary)
        """
        param_mapping = get_parameter_names_for_prompt(selected_parameter_ids)
        results = {}
        
        # Get overall summary
        overall_summary = ai_response.get("overall_summary", "No summary provided.")
        
        # Convert each parameter result
        parameters_data = ai_response.get("parameters", {})
        
        for param_id in selected_parameter_ids:
            param_name = param_mapping.get(param_id)
            if not param_name:
                logger.warning(f"Parameter name not found for ID: {param_id}")
                continue
            
            param_data = parameters_data.get(param_name)
            if not param_data:
                logger.warning(f"No data found for parameter: {param_name}")
                # Create neutral result with error indication
                results[param_name] = ParameterResult(
                    parameter_name=param_name,
                    flag=0,
                    explanation=f"No analysis available for {param_name}",
                    evidence=[],
                    confidence=None
                )
                continue
            
            score_raw = param_data.get("score", 0)
            reason = param_data.get("reason", "No reason provided")
            
            # Convert score to integer (handle string formats like "0", "+1", "-1")
            try:
                if isinstance(score_raw, str):
                    # Remove + sign and convert to int
                    score = int(score_raw.replace("+", "").strip())
                else:
                    score = int(score_raw)
            except (ValueError, TypeError):
                logger.warning(f"Invalid score format: {score_raw}, defaulting to 0")
                score = 0
            
            # Create evidence from reason (simplified - could be enhanced)
            evidence = [
                Evidence(
                    source_type="ai_analysis",
                    source_id="ai_web_search",
                    snippet=reason[:200] if len(reason) > 200 else reason,
                    relevance_score=None
                )
            ]
            
            results[param_name] = ParameterResult(
                parameter_name=param_name,
                flag=score,
                explanation=reason,
                evidence=evidence,
                confidence=None
            )
        
        return results, overall_summary

    async def analyze_ticker(
        self, ticker: str, selected_parameter_ids: List[str]
    ) -> Tuple[Dict[str, ParameterResult], str, Dict[str, Any], bool]:
        """
        Analyze a ticker using OpenAI Agents SDK with web search.
        
        Args:
            ticker: Stock ticker symbol
            selected_parameter_ids: List of parameter IDs to analyze
            
        Returns:
            Tuple of (parameter_results_dict, overall_summary, full_ai_response, ai_error_flag)
            ai_error_flag is True if analysis failed and fallback values were used
        """
        if not self.api_key:
            error_msg = "OPENROUTER_API_KEY not configured"
            logger.error(error_msg)
            return self._create_fallback_results(selected_parameter_ids), "", {}, True
        
        try:
            # Build prompt
            prompt = self._build_prompt(ticker, selected_parameter_ids)
            
            logger.info(f"Starting AI analysis for {ticker} with {len(selected_parameter_ids)} parameters")
            
            # Execute agent using runner
            logger.info(f"Executing agent.run() for {ticker}...")
            result = await self.runner.run(self.agent, prompt)
            
            logger.info(f"Agent execution completed. Result type: {type(result)}")
            logger.info(f"Result attributes: {[attr for attr in dir(result) if not attr.startswith('_')]}")
            
            # Extract response from RunResult
            # RunResult has a 'final_output' attribute that contains the final output
            try:
                # Try to get final_output as string
                response_text = result.final_output_as(str)
                logger.info(f"Extracted response using final_output_as(str), length: {len(response_text)}")
            except (AttributeError, TypeError) as e:
                logger.warning(f"final_output_as(str) failed: {e}, trying alternatives...")
                # Fallback to accessing final_output directly or converting to string
                if hasattr(result, 'final_output'):
                    response_text = str(result.final_output)
                    logger.info(f"Used result.final_output, length: {len(response_text)}")
                else:
                    response_text = str(result)
                    logger.info(f"Used str(result), length: {len(response_text)}")
            
            logger.info(f"AI response received for {ticker}: {response_text[:500]}...")
            logger.info(f"Full response length: {len(response_text)} characters")
            
            # Parse JSON
            logger.info(f"Attempting to extract JSON from response...")
            ai_response_json = self._extract_json_from_response(response_text)
            
            if not ai_response_json:
                logger.error(f"Failed to parse JSON response for {ticker}")
                logger.error(f"Response text (first 1000 chars): {response_text[:1000]}")
                return self._create_fallback_results(selected_parameter_ids), "", {}, True
            
            logger.info(f"Successfully parsed JSON. Keys: {list(ai_response_json.keys()) if isinstance(ai_response_json, dict) else 'Not a dict'}")
            
            # Convert to ParameterResult objects
            logger.info(f"Converting to ParameterResult objects...")
            parameter_results, overall_summary = self._convert_to_parameter_results(
                ai_response_json, selected_parameter_ids
            )
            
            logger.info(f"Successfully analyzed {ticker}: {len(parameter_results)} parameters")
            logger.info(f"Parameter results keys: {list(parameter_results.keys())}")
            logger.info(f"Overall summary length: {len(overall_summary) if overall_summary else 0}")
            
            # Log final return values
            logger.info(f"=== Returning from analyze_ticker ===")
            logger.info(f"Parameter results count: {len(parameter_results)}")
            logger.info(f"Overall summary: {overall_summary[:200] if overall_summary else 'None'}...")
            logger.info(f"Full AI response is dict: {isinstance(ai_response_json, dict)}")
            logger.info(f"AI error flag: False")
            
            return parameter_results, overall_summary, ai_response_json, False
            
        except Exception as e:
            logger.error(f"Error analyzing {ticker} with AI: {e}", exc_info=True)
            return self._create_fallback_results(selected_parameter_ids), "", {}, True

    def _create_fallback_results(
        self, selected_parameter_ids: List[str]
    ) -> Dict[str, ParameterResult]:
        """
        Create fallback results with neutral scores when AI analysis fails.
        
        Args:
            selected_parameter_ids: List of parameter IDs
            
        Returns:
            Dictionary of ParameterResult objects with neutral flags
        """
        param_mapping = get_parameter_names_for_prompt(selected_parameter_ids)
        results = {}
        
        for param_id in selected_parameter_ids:
            param_name = param_mapping.get(param_id, param_id)
            results[param_name] = ParameterResult(
                parameter_name=param_name,
                flag=0,
                explanation=f"AI analysis failed for {param_name}. Using neutral fallback value.",
                evidence=[],
                confidence=None
            )
        
        return results

