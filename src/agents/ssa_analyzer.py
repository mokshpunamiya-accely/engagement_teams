import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv, find_dotenv
from jinja2 import Environment, FileSystemLoader

class SSAAnalyzer:
    """
    Active Signal Analyzer (SSA) using Azure OpenAI LLMs.
    """
    
    def __init__(self):
        # Load environment variables from .env file (search upwards)
        load_dotenv(find_dotenv(usecwd=True))
        
        # Read Azure OpenAI config (using AZURE_LLM_* naming convention)
        azure_api_key = os.getenv("AZURE_LLM_API_KEY")
        azure_endpoint = os.getenv("AZURE_LLM_ENDPOINT")
        azure_api_version = os.getenv("AZURE_LLM_API_VERSION", "2024-05-01-preview")
        azure_deployment = os.getenv("AZURE_LLM_DEPLOYMENT")
        
        if not all([azure_api_key, azure_endpoint, azure_deployment]):
            raise ValueError(
                "Azure OpenAI credentials missing. Please set AZURE_LLM_API_KEY, "
                "AZURE_LLM_ENDPOINT, and AZURE_LLM_DEPLOYMENT in your .env file."
            )
        
        # Initialize Azure OpenAI LLM
        from langchain_openai import AzureChatOpenAI
        self.llm = AzureChatOpenAI(
            azure_endpoint=azure_endpoint,
            api_key=azure_api_key,
            api_version=azure_api_version,
            azure_deployment=azure_deployment,
            temperature=0
        )
        
        # Setup Jinja2 environment for prompts
        current_dir = os.path.dirname(os.path.abspath(__file__))
        template_dir = os.path.join(current_dir, 'prompts')
        self.jinja_env = Environment(loader=FileSystemLoader(template_dir))


    def analyze(self, messages: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Analyze messages to extract SSA metrics.
        """
        if not messages:
            return {
                "goal_clarity": 0.0,
                "progress_momentum": 0.0,
                "blockers": 0.0,
                "emotional_tone": 0.0,
                "confidence": 0.0
            }

        # Render prompt
        template = self.jinja_env.get_template('ssa_analysis.j2')
        # Convert messages to a string representation for the prompt
        messages_str = json.dumps(messages, indent=2)
        prompt_text = template.render(messages=messages_str)

        # Invoke LLM
        # We ask for JSON in the prompt. 
        # For robustness, we could use structured output or a parser, 
        # but for this MVP we'll parse the text.
        response = self.llm.invoke(prompt_text)
        content = response.content.strip()

        # Parse JSON output
        # Handle potential markdown code blocks ```json ... ```
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "")
        elif content.startswith("```"):
            content = content.replace("```", "")
            
        try:
            metrics = json.loads(content)
            return metrics
        except json.JSONDecodeError:
            print(f"Error parsing LLM response: {content}")
            return {
                "goal_clarity": 0.0,
                "progress_momentum": 0.0,
                "blockers": 0.0,
                "emotional_tone": 0.0,
                "confidence": 0.0
            }
