"""
Prompt management service.
Handles prompt retrieval, versioning, and template formatting.
"""

from typing import Optional, List, Dict
from database.models import Prompt, PromptRepository
from database.connection import get_connection


class PromptManager:
    """Manages prompt templates and versioning."""
    
    def __init__(self):
        self.conn = get_connection()
        self.repo = PromptRepository(self.conn)
    
    def get_prompt_for_conversation(self, conversation_type: str) -> Optional[Prompt]:
        """
        Get the active prompt template for a conversation type.
        
        Args:
            conversation_type: Type of conversation
            
        Returns:
            Active prompt template or None
        """
        return self.repo.get_active_by_type(conversation_type)
    
    def format_prompt(
        self,
        prompt: Prompt,
        context: str,
        what_they_said: str,
        what_you_said: Optional[str],
        desired_outcome: str,
        tone: str
    ) -> str:
        """
        Format a prompt template with conversation details.
        
        Args:
            prompt: Prompt template
            context: Conversation context
            what_they_said: What the other person said
            what_you_said: What you've already said (optional)
            desired_outcome: What you want to achieve
            tone: Response tone (polite, assertive, neutral, etc.)
            
        Returns:
            Formatted prompt ready for LLM
        """
        what_you_said_text = what_you_said if what_you_said else "(Nothing yet - this is your first response)"
        
        return prompt.template.format(
            context=context,
            what_they_said=what_they_said,
            what_you_said=what_you_said_text,
            desired_outcome=desired_outcome,
            tone=tone
        )
    
    def get_all_active_prompts(self) -> List[Prompt]:
        """Get all active prompt templates."""
        return self.repo.get_all_active()
    
    def create_new_version(
        self,
        name: str,
        conversation_type: str,
        template: str,
        description: Optional[str] = None
    ) -> int:
        """
        Create a new version of a prompt template.
        
        Args:
            name: Prompt name
            conversation_type: Type of conversation
            template: Prompt template text
            description: Optional description
            
        Returns:
            ID of newly created prompt
        """
        # Get existing versions
        versions = self.repo.get_versions(name)
        next_version = max([p.version for p in versions], default=0) + 1
        
        # Deactivate old versions
        for old_prompt in versions:
            if old_prompt.is_active:
                self.repo.deactivate(old_prompt.id)
        
        # Create new version
        new_prompt = Prompt(
            name=name,
            conversation_type=conversation_type,
            template=template,
            version=next_version,
            is_active=True,
            description=description
        )
        
        return self.repo.create(new_prompt)
    
    def update_prompt(
        self,
        prompt_id: int,
        template: Optional[str] = None,
        is_active: Optional[bool] = None,
        description: Optional[str] = None
    ) -> None:
        """
        Update an existing prompt.
        
        Args:
            prompt_id: ID of prompt to update
            template: New template text (optional)
            is_active: New active status (optional)
            description: New description (optional)
        """
        prompt = self.repo.get_by_id(prompt_id)
        if not prompt:
            raise ValueError(f"Prompt {prompt_id} not found")
        
        if template is not None:
            prompt.template = template
        if is_active is not None:
            prompt.is_active = is_active
        if description is not None:
            prompt.description = description
        
        self.repo.update(prompt)
    
    def get_prompt_versions(self, name: str) -> List[Prompt]:
        """Get all versions of a prompt by name."""
        return self.repo.get_versions(name)
