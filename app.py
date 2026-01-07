"""
Scripter - AI Conversation Response Assistant
Main Streamlit application entry point.
"""

import streamlit as st
from datetime import datetime
from config import config
from database import init_database
from services import ConversationManager
from utils import validate_input


# Page configuration
st.set_page_config(
    page_title="Scripter - AI Conversation Assistant",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_app():
    """Initialize application components."""
    # Validate configuration
    is_valid, error_msg = config.validate()
    if not is_valid:
        st.error(f"⚠️ Configuration Error: {error_msg}")
        st.info("Please create a `.env` file with your OpenAI API key. See `.env.example` for reference.")
        st.stop()
    
    # Initialize database
    try:
        init_database()
    except Exception as e:
        st.error(f"Database initialization error: {e}")
        st.stop()
    
    # Initialize session state
    if 'conversation_manager' not in st.session_state:
        st.session_state.conversation_manager = ConversationManager()
    
    if 'current_responses' not in st.session_state:
        st.session_state.current_responses = None
    
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False
    
    # Model selection state
    if 'llm_provider' not in st.session_state:
        st.session_state.llm_provider = "ollama"
    
    if 'selected_model' not in st.session_state:
        st.session_state.selected_model = config.OLLAMA_MODEL
    
    # Chat state
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []


def render_sidebar():
    """Render sidebar navigation."""
    with st.sidebar:
        st.title("💬 Scripter")
        st.caption("AI Conversation Response Assistant")
        st.divider()
        
        page = st.radio(
            "Navigation",
            ["Generate Response", "Chat", "Conversation History", "About"],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Model Selection
        st.subheader("🤖 AI Model")
        
        st.caption("🖥️ Local LLM (Ollama)")
        
        # Ollama model selection
        model_options = [
            "gemma3:270m",      # Fastest, lightweight
            "llama3.2", 
            "llama3.1:8b", 
            "mistral", 
            "phi3", 
            "codellama",
            "gemma2:2b",        # Also very fast
            "gemma2:9b"         # Larger Gemma
        ]
        default_model = config.OLLAMA_MODEL if config.OLLAMA_MODEL in model_options else "gemma3:270m"
        
        model = st.selectbox(
            "Model",
            model_options,
            index=model_options.index(default_model) if default_model in model_options else 0,
            help="gemma3:270m: Ultra-fast | llama3.2: Balanced | mistral: High quality"
        )
        
        st.caption("💰 100% Free | 🔒 100% Private")
        
        # Check if Ollama is running
        try:
            import requests
            response = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=2)
            if response.status_code == 200:
                st.success("✓ Ollama connected")
            else:
                st.error("✗ Ollama not responding")
        except:
            st.error("✗ Ollama not running")
            st.caption("Start with: `ollama serve`")
        
        # Update model in session state
        st.session_state.selected_model = model
        st.session_state.llm_provider = "ollama"
        
        st.divider()
        st.caption(f"Active: {model}")
        
        return page


def render_generate_page():
    """Render the main response generation page."""
    st.title("Generate Response Script")
    st.markdown("Get AI-powered suggestions for what to say next in your conversations.")
    
    # Input form
    with st.form("conversation_form"):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            conversation_type = st.selectbox(
                "Conversation Type",
                config.CONVERSATION_TYPES,
                help="Select the type of conversation you're having"
            )
        
        with col2:
            selected_tones = st.multiselect(
                "Response Tones",
                config.RESPONSE_TONES,
                default=["Polite", "Assertive", "Neutral"],
                help="Select up to 3 tone variants to generate"
            )
        
        context = st.text_area(
            "Context & Background",
            placeholder="Describe the situation and relevant background information...",
            height=100,
            help="Provide context about the conversation and situation"
        )
        
        what_they_said = st.text_area(
            "What They Said",
            placeholder="Enter what the other person just said...",
            height=100,
            help="The most recent thing the other person said"
        )
        
        what_you_said = st.text_area(
            "What You've Said (Optional)",
            placeholder="Enter what you've already said in this conversation...",
            height=80,
            help="Your previous responses in this conversation (optional)"
        )
        
        desired_outcome = st.text_area(
            "Desired Outcome",
            placeholder="What do you want to achieve with your response?",
            height=80,
            help="Your goal for this conversation"
        )
        
        # Submit button
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            submitted = st.form_submit_button("🎯 Generate Responses", type="primary", use_container_width=True)
        with col2:
            clear = st.form_submit_button("🔄 Clear Form", use_container_width=True)
    
    if clear:
        st.rerun()
    
    if submitted:
        # Validate input
        is_valid, error_msg = validate_input(
            conversation_type, context, what_they_said, 
            desired_outcome, what_you_said
        )
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
            return
        
        if not selected_tones:
            st.error("❌ Please select at least one response tone")
            return
        
        if len(selected_tones) > 3:
            st.warning("⚠️ Generating more than 3 tones may take longer and cost more")
        
        # Generate responses
        with st.spinner("🤔 Analyzing conversation and generating responses..."):
            try:
                result = st.session_state.conversation_manager.generate_responses(
                    conversation_type=conversation_type,
                    context=context,
                    what_they_said=what_they_said,
                    what_you_said=what_you_said if what_you_said else None,
                    desired_outcome=desired_outcome,
                    tones=selected_tones,
                    llm_provider=st.session_state.llm_provider,
                    llm_model=st.session_state.selected_model
                )
                st.session_state.current_responses = result
                st.success("✅ Responses generated successfully!")
                
            except Exception as e:
                st.error(f"❌ Error generating responses: {str(e)}")
                return
    
    # Display responses
    if st.session_state.current_responses:
        st.divider()
        st.subheader("Generated Response Scripts")
        
        responses = st.session_state.current_responses["responses"]
        
        # Create tabs for each tone
        if len(responses) > 1:
            tabs = st.tabs([r["tone"] for r in responses])
            for tab, response in zip(tabs, responses):
                with tab:
                    render_response_card(response)
        else:
            render_response_card(responses[0])


def render_response_card(response: dict):
    """Render a single response card."""
    if response.get("error"):
        st.error(response["response_text"])
        return
    
    # Response script
    st.markdown("#### 📝 Response Script")
    response_container = st.container(border=True)
    with response_container:
        st.markdown(f"**{response['response_text']}**")
        
        # Copy button
        st.code(response['response_text'], language=None)
    
    # Explanation
    with st.expander("💡 Why This Works", expanded=True):
        st.write(response['explanation'])
    
    # Action buttons
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("📋 Copy to Clipboard", key=f"copy_{response['tone']}", use_container_width=True):
            st.success("Copied! (Use Ctrl+C on the code block above)")


def render_chat_page():
    """Render the chat interface page."""
    st.title("💬 Chat with AI")
    st.caption("Have a natural conversation with the model")
    
    # Chat container
    chat_container = st.container()
    
    # Display chat history
    with chat_container:
        for message in st.session_state.chat_history:
            role = message["role"]
            content = message["content"]
            
            if role == "user":
                st.chat_message("user").write(content)
            else:
                st.chat_message("assistant").write(content)
    
    # Chat input
    user_input = st.chat_input("Type your message...")
    
    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Display user message immediately
        with chat_container:
            st.chat_message("user").write(user_input)
        
        # Generate AI response with context
        try:
            import requests
            
            # Build context from chat history
            context_messages = []
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    context_messages.append(f"User: {msg['content']}")
                else:
                    context_messages.append(f"Assistant: {msg['content']}")
            
            # Create prompt with full context
            conversation_context = "\n".join(context_messages)
            
            # Call Ollama API with context
            response = requests.post(
                f"{config.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": st.session_state.selected_model,
                    "prompt": conversation_context,
                    "stream": False,
                    "options": {
                        "temperature": 0.8,
                        "num_predict": 500
                    }
                },
                timeout=120
            )
            
            if response.status_code == 200:
                ai_response = response.json()["response"]
                
                # Add AI response to history
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": ai_response
                })
                
                # Display AI response
                with chat_container:
                    st.chat_message("assistant").write(ai_response)
                
                # Rerun to update the display
                st.rerun()
            else:
                st.error(f"Error: {response.text}")
                
        except Exception as e:
            st.error(f"Failed to generate response: {str(e)}")
    
    # Clear chat button
    st.divider()
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()
    with col2:
        st.caption(f"{len(st.session_state.chat_history)} messages in conversation")


def render_history_page():
    """Render conversation history page."""
    st.title("Conversation History")
    st.markdown("Review your past conversations and generated responses.")
    
    # Filters
    col1, col2 = st.columns([2, 1])
    with col1:
        filter_type = st.selectbox(
            "Filter by Type",
            ["All"] + config.CONVERSATION_TYPES
        )
    with col2:
        limit = st.number_input("Show Last", min_value=5, max_value=50, value=10, step=5)
    
    # Get history
    try:
        history = st.session_state.conversation_manager.get_conversation_history(
            conversation_type=filter_type if filter_type != "All" else None,
            limit=limit
        )
        
        if not history:
            st.info("No conversation history yet. Generate some responses to get started!")
            return
        
        # Display conversations
        for conv in history:
            with st.expander(
                f"**{conv['conversation_type']}** - {conv['created_at'][:16]}",
                expanded=False
            ):
                st.markdown(f"**Context:** {conv['context']}")
                st.markdown(f"**They Said:** {conv['what_they_said']}")
                if conv['what_you_said']:
                    st.markdown(f"**You Said:** {conv['what_you_said']}")
                st.markdown(f"**Desired Outcome:** {conv['desired_outcome']}")
                
                st.divider()
                st.markdown("**Generated Responses:**")
                
                for resp in conv['responses']:
                    with st.container(border=True):
                        st.markdown(f"**{resp['tone']}**")
                        st.write(resp['response_text'])
                        with st.expander("Explanation"):
                            st.write(resp['explanation'])
    
    except Exception as e:
        st.error(f"Error loading history: {e}")


def render_about_page():
    """Render about page."""
    st.title("About Scripter")
    
    st.markdown("""
    ## What is Scripter?
    
    Scripter is an AI-powered conversation assistant that helps you decide what to say next in real-life situations. 
    It analyzes conversation context and generates natural, spoken-style response scripts tailored to your specific needs.
    
    ## How It Works
    
    1. **Choose Conversation Type** - Select from friendly discussions, negotiations, conflict resolution, and more
    2. **Provide Context** - Describe the situation and what's been said
    3. **Set Your Goal** - Specify what you want to achieve
    4. **Get Response Scripts** - Receive multiple response variants with explanations
    5. **Use or Adapt** - Copy the script or use it as inspiration
    
    ## Key Features
    
    - **Multiple Tone Variants** - Get polite, assertive, neutral, and other response styles
    - **Clear Explanations** - Understand why each response is effective
    - **Conversation History** - Review past interactions for learning
    - **Smart Prompts** - Versioned, conversation-type-specific templates
    - **Privacy-First** - Your data stays local in SQLite
    
    ## Technology Stack
    
    - **Frontend**: Streamlit
    - **Backend**: Python 3.9+
    - **Database**: SQLite
    - **AI Model**: OpenAI GPT-4
    
    ## Architecture
    
    Scripter uses a modular architecture with clear separation between:
    - UI Layer (Streamlit)
    - Orchestration Layer (Conversation Manager)
    - Prompt Management (Version-controlled templates)
    - LLM Integration (OpenAI API)
    - Storage Layer (SQLite)
    
    ## Security & Privacy
    
    - API keys stored securely in environment variables
    - Conversations stored locally (not sent to external services except OpenAI)
    - No automatic message sending
    - You control what's saved and shared
    
    ## Phase 1 Scope
    
    This is Phase 1 - text-only interaction. Future phases may include:
    - Speech-to-text input
    - Real-time tone analysis
    - Live conversation assistance
    - Multi-language support
    
    ## Support
    
    For issues or questions, check your `.env` configuration and ensure:
    - Your OpenAI API key is valid
    - You have internet connectivity
    - The database file has proper permissions
    
    ---
    
    **Version**: 1.0.0 (Phase 1)  
    **Last Updated**: January 2026
    """)


def main():
    """Main application entry point."""
    # Initialize app
    init_app()
    
    # Render sidebar and get selected page
    page = render_sidebar()
    
    # Render selected page
    if page == "Generate Response":
        render_generate_page()
    elif page == "Chat":
        render_chat_page()
    elif page == "Conversation History":
        render_history_page()
    elif page == "About":
        render_about_page()


if __name__ == "__main__":
    main()
