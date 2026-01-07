# 🚀 Scripter - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Internet connection

## Setup Steps

### 1️⃣ Install Dependencies

```bash
cd "c:\Project\Scripter"
pip install -r requirements.txt
```

This installs:
- `streamlit` - Web UI framework
- `openai` - OpenAI API client
- `python-dotenv` - Environment variable management

### 2️⃣ Configure API Key

Create a `.env` file in the project root:

```bash
# Copy the example file
copy .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4o
DATABASE_PATH=database/scripter.db
```

⚠️ **Important**: Never commit your `.env` file to version control!

### 3️⃣ Run the Application

```bash
streamlit run app.py
```

The app will:
1. ✅ Validate your configuration
2. ✅ Initialize the SQLite database
3. ✅ Seed initial prompt templates
4. ✅ Open in your browser at `http://localhost:8501`

## First Use

### Generate Your First Response

1. **Select Conversation Type**: Choose from the dropdown (e.g., "Friendly Discussion")

2. **Choose Response Tones**: Select 1-3 tones (e.g., Polite, Assertive, Neutral)

3. **Fill in the form**:
   - **Context**: "I'm discussing a new project with my colleague"
   - **What They Said**: "I'm not sure if I have time for this right now"
   - **What You've Said**: (leave empty for first response)
   - **Desired Outcome**: "Keep them interested without being pushy"

4. **Click "Generate Responses"** 🎯

5. **Review the results**:
   - Each tone variant appears in a separate tab
   - Copy the response you like
   - Read the explanation to understand why it works

### View History

Click **"Conversation History"** in the sidebar to see all your past conversations and responses.

## Troubleshooting

### ❌ "OpenAI API key not found"

**Solution**: Make sure you created a `.env` file with your API key.

```bash
# Check if .env exists
dir .env

# If not, copy from example
copy .env.example .env
```

### ❌ "Invalid OpenAI API key format"

**Solution**: Your API key should start with `sk-`. Get a valid key from [OpenAI Platform](https://platform.openai.com/api-keys).

### ❌ "Error generating response"

**Possible causes**:
- No internet connection
- Invalid API key
- OpenAI service down
- Insufficient API credits

**Solution**: Check your OpenAI account and ensure you have available credits.

### ❌ Database errors

**Solution**: Delete the database and restart:

```bash
del database\scripter.db
streamlit run app.py
```

## Testing Your Setup

Run the test script to verify everything works:

```bash
python setup_and_test.py
```

This will:
1. ✓ Test configuration
2. ✓ Test API connection
3. ✓ Initialize database
4. ✓ Run a minimal example (optional)

## Usage Tips

### 💡 Best Practices

1. **Be Specific**: Provide detailed context for better responses
2. **Limit Tones**: Use 1-3 tone variants to save time and cost
3. **Iterate**: Use generated responses as inspiration, not scripts
4. **Learn**: Read explanations to improve your communication skills

### 💰 Cost Management

- Each response generation costs ~$0.01-0.05 (depending on length)
- Generating 3 tones costs ~$0.03-0.15
- Monitor your OpenAI usage at [Usage Dashboard](https://platform.openai.com/usage)

### 🔒 Privacy & Security

- ✅ Conversations stored locally (SQLite)
- ✅ API key never exposed or logged
- ✅ No telemetry or tracking
- ✅ You control all data

## Common Workflows

### Workflow 1: Quick Response

```
1. Select conversation type
2. Paste what they said
3. Describe desired outcome
4. Generate → Copy → Use
```

### Workflow 2: Complex Negotiation

```
1. Provide detailed context
2. Include conversation history
3. Generate multiple tones
4. Compare explanations
5. Choose or combine approaches
```

### Workflow 3: Learning Mode

```
1. Generate responses for past situations
2. Compare AI suggestions with what you said
3. Read explanations
4. Apply lessons to future conversations
```

## Project Structure

```
Scripter/
├── app.py                  # 👈 Main application (run this)
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env                    # 🔑 Your API key (create this)
│
├── database/               # SQLite database
│   ├── models.py          # Data models & schema
│   └── connection.py      # DB connection
│
├── services/               # Core business logic
│   ├── prompt_manager.py  # Prompt versioning
│   ├── llm_service.py     # OpenAI integration
│   └── conversation_manager.py  # Orchestration
│
├── prompts/                # Prompt templates
│   └── templates.py       # Initial prompts
│
└── utils/                  # Utilities
    └── validators.py      # Input validation
```

## Next Steps

### Customize Prompts

View and edit prompts in the database:

```python
# Coming soon: Prompt management UI
```

For now, prompts are in `prompts/templates.py`. You can:
1. Edit existing prompts
2. Add new conversation types
3. Adjust tone instructions

### Add More Conversation Types

Edit `config.py`:

```python
CONVERSATION_TYPES = [
    "Friendly Discussion",
    "Conflict Resolution",
    # Add your own:
    "Job Interview",
    "Dating Conversation",
    # etc.
]
```

Then create corresponding prompts in `prompts/templates.py`.

## Getting Help

### Check the Documentation

- **README.md** - Overview and features
- **ARCHITECTURE.md** - Deep technical documentation
- **setup_and_test.py** - Automated setup and testing

### Common Questions

**Q: Can I use a different AI model?**  
A: Yes! Change `OPENAI_MODEL` in `.env` to `gpt-4-turbo`, `gpt-3.5-turbo`, etc.

**Q: Is my data sent anywhere?**  
A: Only to OpenAI for response generation (per their privacy policy). Everything else stays local.

**Q: Can I use this offline?**  
A: No, it requires internet to call OpenAI API. However, Phase 2 may include local models.

**Q: How do I backup my conversations?**  
A: Copy the `database/scripter.db` file to a safe location.

**Q: Can I export conversations?**  
A: Not yet - coming in a future update. For now, the data is in SQLite format.

## Support & Feedback

For issues, suggestions, or questions:
1. Check this guide
2. Review the error message carefully
3. Verify your `.env` configuration
4. Test your API key at [OpenAI Platform](https://platform.openai.com)

---

## 🎉 You're Ready!

Start generating better responses and improving your conversations!

```bash
streamlit run app.py
```

Happy conversing! 💬
