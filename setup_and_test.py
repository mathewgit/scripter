"""
Scripter - Quick Setup & Getting Started Guide
"""

# =============================================================================
# STEP 1: INSTALL DEPENDENCIES
# =============================================================================

print("Installing required packages...")
# Run in terminal:
# pip install -r requirements.txt


# =============================================================================
# STEP 2: CONFIGURE ENVIRONMENT
# =============================================================================

print("\nConfiguring environment...")

# Create .env file with your OpenAI API key
env_content = """
# OpenAI API Configuration
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4o

# Database Configuration
DATABASE_PATH=database/scripter.db

# Application Settings
APP_NAME=Scripter
DEBUG_MODE=false
"""

# Save this to .env file (copy from .env.example)
print("✓ Create .env file with your OpenAI API key")


# =============================================================================
# STEP 3: TEST CONFIGURATION
# =============================================================================

print("\nTesting configuration...")

from config import config
from services import LLMService

def test_config():
    """Test that configuration is valid."""
    is_valid, error = config.validate()
    if not is_valid:
        print(f"❌ Configuration error: {error}")
        return False
    
    print("✓ Configuration valid")
    return True

def test_api_connection():
    """Test OpenAI API connection."""
    try:
        llm = LLMService()
        if llm.validate_api_key():
            print("✓ OpenAI API connection successful")
            return True
        else:
            print("❌ OpenAI API connection failed")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# =============================================================================
# STEP 4: INITIALIZE DATABASE
# =============================================================================

print("\nInitializing database...")

from database import init_database

def setup_database():
    """Initialize database with schema and seed data."""
    try:
        init_database()
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False


# =============================================================================
# STEP 5: MINIMAL WORKING EXAMPLE
# =============================================================================

def minimal_example():
    """
    Minimal working example that generates a response.
    This demonstrates the core functionality without the UI.
    """
    print("\n" + "="*60)
    print("MINIMAL WORKING EXAMPLE")
    print("="*60 + "\n")
    
    from services import ConversationManager
    
    # Create conversation manager
    manager = ConversationManager()
    
    # Example conversation input
    conversation_input = {
        "conversation_type": "Friendly Discussion",
        "context": "Talking with a colleague about starting a new project together",
        "what_they_said": "I'm not sure if I have time for this right now",
        "what_you_said": None,
        "desired_outcome": "Keep them interested without being pushy",
        "tones": ["Polite", "Empathetic"]
    }
    
    print("Input:")
    print(f"  Type: {conversation_input['conversation_type']}")
    print(f"  Context: {conversation_input['context']}")
    print(f"  They said: {conversation_input['what_they_said']}")
    print(f"  Goal: {conversation_input['desired_outcome']}")
    print(f"  Tones: {', '.join(conversation_input['tones'])}")
    print("\nGenerating responses...\n")
    
    try:
        # Generate responses
        result = manager.generate_responses(**conversation_input)
        
        # Display results
        print("✓ Generated responses successfully!\n")
        print(f"Conversation ID: {result['conversation_id']}")
        print(f"Prompt Used: {result['prompt_used']}\n")
        
        for response in result['responses']:
            print("-" * 60)
            print(f"TONE: {response['tone']}")
            print("-" * 60)
            print(f"\nRESPONSE:")
            print(f"{response['response_text']}\n")
            print(f"WHY THIS WORKS:")
            print(f"{response['explanation']}\n")
        
        print("="*60)
        print("Example completed successfully!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# =============================================================================
# STEP 6: RUN THE APPLICATION
# =============================================================================

def run_app():
    """Instructions for running the full Streamlit app."""
    print("\n" + "="*60)
    print("RUNNING THE FULL APPLICATION")
    print("="*60)
    print("\nTo run the Streamlit web interface:")
    print("\n  streamlit run app.py")
    print("\nThe app will open in your browser at http://localhost:8501")
    print("="*60)


# =============================================================================
# MAIN SETUP ROUTINE
# =============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SCRIPTER - SETUP & VERIFICATION")
    print("="*60 + "\n")
    
    # Run setup checks
    steps_passed = 0
    total_steps = 3
    
    if test_config():
        steps_passed += 1
    
    if test_api_connection():
        steps_passed += 1
    
    if setup_database():
        steps_passed += 1
    
    print(f"\n✓ Setup: {steps_passed}/{total_steps} steps completed")
    
    if steps_passed == total_steps:
        print("\n✓ All systems ready!")
        
        # Ask to run minimal example
        print("\nWould you like to run the minimal working example?")
        response = input("Enter 'y' to run example, or any other key to skip: ")
        
        if response.lower() == 'y':
            minimal_example()
        
        # Show how to run full app
        run_app()
    else:
        print("\n⚠️ Some setup steps failed. Please fix errors above and try again.")
