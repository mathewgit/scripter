"""
Conversation Manager - Orchestration Layer
Coordinates between prompts, LLM, and database to generate responses.
"""

from typing import Dict, List, Optional
from database.models import (
    Conversation, Response,
    ConversationRepository, ResponseRepository
)
from database.connection import get_connection
from .prompt_manager import PromptManager
from .llm_service import LLMService
from config import config


class ConversationManager:
    """Orchestrates conversation processing and response generation."""
    
    def __init__(self):
        self.conn = get_connection()
        self.conversation_repo = ConversationRepository(self.conn)
        self.response_repo = ResponseRepository(self.conn)
        self.prompt_manager = PromptManager()
        # LLM service will be created per request with selected provider/model
    
    def generate_responses(
        self,
        conversation_type: str,
        context: str,
        what_they_said: str,
        what_you_said: Optional[str],
        desired_outcome: str,
        tones: List[str],
        llm_provider: Optional[str] = None,
        llm_model: Optional[str] = None
    ) -> Dict:
        """
        Generate responses for multiple tones and save to database.
        
        Args:
            conversation_type: Type of conversation
            context: Background context
            what_they_said: What the other person said
            what_you_said: What you've already said (optional)
            desired_outcome: What you want to achieve
            tones: List of tones to generate (e.g., ["Polite", "Assertive"])
            llm_provider: LLM provider to use (openai or ollama)
            llm_model: Specific model to use
            
        Returns:
            Dictionary with conversation_id and list of responses
        """
        # 1. Save conversation to database
        conversation = Conversation(
            conversation_type=conversation_type,
            context=context,
            what_they_said=what_they_said,
            what_you_said=what_you_said,
            desired_outcome=desired_outcome
        )
        conversation_id = self.conversation_repo.create(conversation)
        
        # 2. Get appropriate prompt template
        prompt = self.prompt_manager.get_prompt_for_conversation(conversation_type)
        if not prompt:
            raise ValueError(f"No active prompt found for conversation type: {conversation_type}")
        
        # 3. Create LLM service with selected provider/model
        llm_service = LLMService(provider=llm_provider, model=llm_model)
        
        # 4. Generate responses for each tone
        responses = []
        for tone in tones:
            try:
                # Format prompt with conversation details
                formatted_prompt = self.prompt_manager.format_prompt(
                    prompt=prompt,
                    context=context,
                    what_they_said=what_they_said,
                    what_you_said=what_you_said,
                    desired_outcome=desired_outcome,
                    tone=tone
                )
                
                # Generate response via LLM
                llm_result = llm_service.generate_response(formatted_prompt)
                
                # Save response to database
                response = Response(
                    conversation_id=conversation_id,
                    tone=tone,
                    response_text=llm_result["response"],
                    explanation=llm_result["explanation"],
                    prompt_used=prompt.name,
                    model_used=llm_result["model_used"]
                )
                response_id = self.response_repo.create(response)
                response.id = response_id
                
                responses.append({
                    "tone": tone,
                    "response_text": llm_result["response"],
                    "explanation": llm_result["explanation"],
                    "response_id": response_id
                })
                
            except Exception as e:
                # Log error but continue with other tones
                responses.append({
                    "tone": tone,
                    "response_text": f"Error generating response: {str(e)}",
                    "explanation": "An error occurred during generation.",
                    "error": True
                })
        
        return {
            "conversation_id": conversation_id,
            "responses": responses,
            "prompt_used": prompt.name
        }
    
    def get_conversation_history(
        self,
        conversation_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Get conversation history with responses.
        
        Args:
            conversation_type: Filter by conversation type (optional)
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversations with their responses
        """
        # Get conversations
        if conversation_type:
            conversations = self.conversation_repo.get_by_type(conversation_type, limit)
        else:
            conversations = self.conversation_repo.get_recent(limit)
        
        # Enrich with responses
        result = []
        for conv in conversations:
            responses = self.response_repo.get_by_conversation(conv.id)
            result.append({
                "id": conv.id,
                "conversation_type": conv.conversation_type,
                "context": conv.context,
                "what_they_said": conv.what_they_said,
                "what_you_said": conv.what_you_said,
                "desired_outcome": conv.desired_outcome,
                "created_at": conv.created_at,
                "responses": [
                    {
                        "tone": r.tone,
                        "response_text": r.response_text,
                        "explanation": r.explanation
                    }
                    for r in responses
                ]
            })
        
        return result
    
    def get_conversation_by_id(self, conversation_id: int) -> Optional[Dict]:
        """Get a specific conversation with all its responses."""
        conv = self.conversation_repo.get_by_id(conversation_id)
        if not conv:
            return None
        
        responses = self.response_repo.get_by_conversation(conversation_id)
        
        return {
            "id": conv.id,
            "conversation_type": conv.conversation_type,
            "context": conv.context,
            "what_they_said": conv.what_they_said,
            "what_you_said": conv.what_you_said,
            "desired_outcome": conv.desired_outcome,
            "created_at": conv.created_at,
            "responses": [
                {
                    "tone": r.tone,
                    "response_text": r.response_text,
                    "explanation": r.explanation,
                    "created_at": r.created_at
                }
                for r in responses
            ]
        }
