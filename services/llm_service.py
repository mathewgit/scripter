"""
LLM Service for local LLMs via Ollama.
Handles API calls, response parsing, and error handling.
"""

import re
import requests
from typing import Dict, Optional
from config import config


class LLMService:
    """Service for interacting with Ollama (local LLMs)."""
    
    def __init__(self, provider: str = None, model: str = None):
        """
        Initialize LLM service with Ollama.
        
        Args:
            provider: Not used (kept for compatibility)
            model: Model name to use. Defaults to config.
        """
        self.provider = "ollama"
        self.base_url = config.OLLAMA_BASE_URL
        self.model = model or config.OLLAMA_MODEL
        
        # Verify Ollama is running
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise ValueError("Ollama is not running. Please start Ollama first.")
        except requests.exceptions.RequestException:
            raise ValueError("Cannot connect to Ollama. Please ensure Ollama is running at " + self.base_url)
    
    def generate_response(
        self,
        formatted_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, str]:
        """
        Generate a response using Ollama.
        
        Args:
            formatted_prompt: Complete prompt with all context
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Dictionary with 'response' and 'explanation' keys
            
        Raises:
            Exception: If API call fails or response cannot be parsed
        """
        try:
            # Construct system + user message
            full_prompt = (
                "You are an expert communication coach who helps people navigate conversations effectively.\n\n"
                + formatted_prompt
            )
            
            # Call Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                },
                timeout=120  # Ollama can be slower
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama API error: {response.text}")
            
            raw_response = response.json()["response"]
            parsed = self._parse_response(raw_response)
            
            return {
                "response": parsed["response"],
                "explanation": parsed["explanation"],
                "raw": raw_response,
                "model_used": f"{self.model} (Ollama)"
            }
        except Exception as e:
            raise Exception(f"Error generating response: {str(e)}")
    
    def _parse_response(self, raw_response: str) -> Dict[str, str]:
        """
        Parse the structured response from the LLM.
        Expected format:
        RESPONSE:
        [response text]
        
        EXPLANATION:
        [explanation text]
        
        Args:
            raw_response: Raw text from LLM
            
        Returns:
            Dictionary with parsed 'response' and 'explanation'
        """
        # Try to extract RESPONSE section
        response_match = re.search(
            r'RESPONSE:\s*\n(.*?)(?=\n\s*EXPLANATION:|$)',
            raw_response,
            re.DOTALL | re.IGNORECASE
        )
        
        # Try to extract EXPLANATION section
        explanation_match = re.search(
            r'EXPLANATION:\s*\n(.*?)$',
            raw_response,
            re.DOTALL | re.IGNORECASE
        )
        
        if response_match and explanation_match:
            return {
                "response": response_match.group(1).strip(),
                "explanation": explanation_match.group(1).strip()
            }
        else:
            # Fallback: treat entire response as the script
            return {
                "response": raw_response.strip(),
                "explanation": "No explanation provided."
            }
    
    def validate_api_key(self) -> bool:
        """
        Validate that Ollama is accessible.
        
        Returns:
            True if Ollama is running, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
