# Scripter - AI Conversation Response Assistant

**Scripter** helps you decide what to say next in real-life situations by generating clear, natural, spoken-style response scripts.

## Overview

This application analyzes conversation context and generates appropriate response scripts for various situations:
- Meetings and professional discussions
- Difficult conversations and conflict resolution
- Negotiations and persuasion
- Personal conversations and clarifications

## Features (Phase 1 - Text Only)

✅ **Text-based input** - Type conversation context and goals  
✅ **Contextual analysis** - Understands situation, intent, and tone  
✅ **Multiple response variants** - Polite, assertive, neutral options  
✅ **Explanation provided** - Learn why each response works  
✅ **Prompt versioning** - Stored and managed in SQLite  
✅ **Secure API key management** - Environment-based secrets  
✅ **Conversation history** - Review past interactions  

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Streamlit Frontend                     │
│              (User Input & Response Display)             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                 Application Layer                        │
│          (Conversation Manager & Orchestration)          │
└────┬───────────────┬────────────────┬───────────────────┘
     │               │                │
┌────▼────┐   ┌──────▼──────┐   ┌────▼──────┐
│ Prompt  │   │     LLM     │   │  Storage  │
│ Manager │   │ Integration │   │   Layer   │
│         │   │  (OpenAI)   │   │  (SQLite) │
└─────────┘   └─────────────┘   └───────────┘
```

## Technology Stack

- **Backend**: Python 3.9+
- **Frontend**: Streamlit
- **Database**: SQLite
- **LLM**: OpenAI API (GPT-4)
- **Environment Management**: python-dotenv

## Project Structure

```
Scripter/
├── app.py                          # Streamlit frontend entry point
├── config.py                       # Configuration and settings
├── requirements.txt                # Python dependencies
├── .env.example                    # Example environment variables
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
│
├── database/
│   ├── __init__.py
│   ├── models.py                   # SQLite schema and models
│   ├── connection.py               # Database connection management
│   └── scripter.db                 # SQLite database (created on first run)
│
├── services/
│   ├── __init__.py
│   ├── prompt_manager.py           # Prompt versioning and retrieval
│   ├── llm_service.py              # OpenAI API integration
│   └── conversation_manager.py     # Orchestration and conversation logic
│
├── prompts/
│   ├── __init__.py
│   └── templates.py                # Initial prompt templates
│
└── utils/
    ├── __init__.py
    └── validators.py               # Input validation utilities
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o
DATABASE_PATH=database/scripter.db
```

### 3. Initialize Database

The database will be automatically created on first run with initial prompt templates.

### 4. Run Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. **Select Conversation Type**: Choose the type of conversation (e.g., friendly, conflict resolution, negotiation)
2. **Enter Context**: Provide background information about the situation
3. **What They Said**: Input what the other person has said
4. **What You Said** (optional): Include your previous responses
5. **Desired Outcome**: Specify what you want to achieve
6. **Generate Responses**: Click to generate response scripts
7. **Choose Variant**: Select polite, assertive, or neutral tone
8. **Copy & Use**: Copy the script and use it in your conversation

## Prompt Management

All prompts are stored in SQLite with versioning support:

- **View Prompts**: See all available prompt templates
- **Edit Prompts**: Modify existing prompts (creates new version)
- **Version History**: Track prompt changes over time
- **Activate/Deactivate**: Control which prompts are available

## Security Best Practices

✅ API keys stored in environment variables (never committed)  
✅ `.env` file excluded from version control  
✅ Conversation history stored locally (not sent to external services)  
✅ Minimal data retention - you control what's saved  

## Future Enhancements (Phase 2+)

🔮 **Speech-to-Text Module** - Voice input support  
🔮 **Real-time Tone Detection** - Analyze emotional context  
🔮 **Live Conversation Assistance** - Real-time response suggestions  
🔮 **Multi-language Support** - Generate responses in different languages  
🔮 **Mobile App** - Native mobile experience  
🔮 **Conversation Analytics** - Learn from past interactions  

## Troubleshooting

### OpenAI API Errors
- Verify your API key is correct in `.env`
- Check your OpenAI account has available credits
- Ensure you have access to the specified model

### Database Errors
- Delete `database/scripter.db` and restart to reinitialize
- Check file permissions on the database directory

### Streamlit Issues
- Clear Streamlit cache: delete `.streamlit/` folder
- Restart the application

## Contributing

This is a personal project. For suggestions or issues, document them in your personal notes.

## License

Personal use only.
