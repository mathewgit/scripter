"""
Input validation utilities.
Ensures user input meets requirements before processing.
"""

from typing import Optional


class InputValidationError(Exception):
    """Raised when input validation fails."""
    pass


def validate_input(
    conversation_type: str,
    context: str,
    what_they_said: str,
    desired_outcome: str,
    what_you_said: Optional[str] = None
) -> tuple[bool, str]:
    """
    Validate conversation input.
    
    Args:
        conversation_type: Type of conversation
        context: Conversation context
        what_they_said: What the other person said
        desired_outcome: What you want to achieve
        what_you_said: What you've already said (optional)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check required fields are not empty
    if not conversation_type or not conversation_type.strip():
        return False, "Conversation type is required"
    
    if not context or not context.strip():
        return False, "Context is required. Please describe the situation."
    
    if not what_they_said or not what_they_said.strip():
        return False, "Please enter what the other person said."
    
    if not desired_outcome or not desired_outcome.strip():
        return False, "Please specify what you want to achieve."
    
    # Check minimum lengths
    if len(context.strip()) < 10:
        return False, "Context is too short. Please provide more details (at least 10 characters)."
    
    if len(what_they_said.strip()) < 5:
        return False, "Please provide more detail about what they said (at least 5 characters)."
    
    if len(desired_outcome.strip()) < 5:
        return False, "Please provide more detail about your desired outcome (at least 5 characters)."
    
    # Check maximum lengths (to prevent excessive token usage)
    if len(context) > 2000:
        return False, "Context is too long. Please keep it under 2000 characters."
    
    if len(what_they_said) > 1000:
        return False, "What they said is too long. Please keep it under 1000 characters."
    
    if len(desired_outcome) > 500:
        return False, "Desired outcome is too long. Please keep it under 500 characters."
    
    if what_you_said and len(what_you_said) > 1000:
        return False, "What you said is too long. Please keep it under 1000 characters."
    
    return True, ""
