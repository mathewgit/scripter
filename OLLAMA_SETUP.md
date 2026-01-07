# Using Local LLMs with Scripter

You can now use **Ollama** (free, local LLMs) instead of OpenAI!

## 🚀 Quick Setup for Ollama

### Step 1: Install Ollama

**Windows:**
```powershell
# Download and install from:
https://ollama.ai/download/windows
```

**Alternative (winget):**
```powershell
winget install Ollama.Ollama
```

### Step 2: Download a Model

After Ollama is installed, open a new terminal and pull a model:

```powershell
# Recommended models:
ollama pull llama3.2        # Fast, good quality (4.7GB)
ollama pull mistral         # Very capable (7.2GB)
ollama pull llama3.1:8b     # Larger, better quality (4.7GB)
ollama pull codellama       # Good for technical conversations (7GB)
```

### Step 3: Start Ollama

Ollama runs automatically as a service after installation. Verify it's running:

```powershell
ollama list
```

You should see your downloaded models.

### Step 4: Configure Scripter

Edit your `.env` file:

```env
# Switch to Ollama
LLM_PROVIDER=ollama

# Specify which model to use
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434

# Keep OpenAI config for switching back if needed
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o
```

### Step 5: Restart Scripter

```powershell
streamlit run app.py
```

That's it! Now you're using a **free, local LLM** with no API costs! 🎉

---

## 🔄 Switching Between Providers

Simply change `LLM_PROVIDER` in your `.env` file:

### Use OpenAI (Cloud, Paid):
```env
LLM_PROVIDER=openai
```

### Use Ollama (Local, Free):
```env
LLM_PROVIDER=ollama
```

Restart the app after changing providers.

---

## 📊 Comparison

| Feature | OpenAI | Ollama (Local) |
|---------|---------|----------------|
| **Cost** | ~$0.003/response | FREE |
| **Speed** | 2-3 seconds | 5-15 seconds (varies by hardware) |
| **Quality** | Excellent | Good to Very Good |
| **Privacy** | Sent to OpenAI | 100% Local |
| **Internet** | Required | Not required |
| **Setup** | API key only | Install + download models |

---

## 🎯 Recommended Models

### For Fast Responses:
- **llama3.2** (4.7GB) - Best balance of speed and quality
- **phi3** (2.3GB) - Fastest, good for simple conversations

### For Best Quality:
- **llama3.1:8b** (4.7GB) - Excellent quality
- **mistral** (7.2GB) - Very capable, great reasoning

### For Technical Conversations:
- **codellama** (7GB) - Better at professional/technical language
- **deepseek-coder** (6.7GB) - Excellent for workplace scenarios

---

## 🐛 Troubleshooting

### "Cannot connect to Ollama"

**Solution:**
```powershell
# Check if Ollama is running
ollama list

# If not, start it
ollama serve
```

### "Model not found"

**Solution:**
```powershell
# List available models
ollama list

# Pull the model you want
ollama pull llama3.2
```

### Responses are slow

**Tips:**
- Use a smaller model (llama3.2, phi3)
- Upgrade your hardware (more RAM/better CPU helps)
- Switch back to OpenAI for important conversations

### Responses are low quality

**Solutions:**
- Try a larger model (llama3.1:8b, mistral)
- Adjust temperature in the code (lower = more focused)
- Switch to OpenAI for critical conversations

---

## 💡 Best Practice: Hybrid Approach

**Use Ollama for:**
- Practice and experimentation
- Personal conversations (privacy)
- High-volume usage (cost savings)

**Use OpenAI for:**
- Important business conversations
- When you need the best quality
- Time-sensitive situations (faster)

Simply switch `LLM_PROVIDER` in `.env` as needed!

---

## 🔧 Advanced: Custom Ollama Settings

You can customize Ollama behavior by editing `services/llm_service.py`:

```python
# In _generate_ollama method:
"options": {
    "temperature": 0.7,      # Lower = more focused (0.1-1.0)
    "num_predict": 1000,     # Max tokens
    "top_p": 0.9,           # Nucleus sampling
    "top_k": 40,            # Top-k sampling
}
```

---

## 📚 Learn More

- **Ollama Documentation**: https://github.com/ollama/ollama
- **Available Models**: https://ollama.ai/library
- **Model Performance**: Compare at https://ollama.ai/benchmarks

---

## ✅ You're All Set!

You now have the flexibility to use:
- ☁️ **OpenAI** - Premium cloud AI
- 🖥️ **Ollama** - Free local AI

Switch anytime by changing one line in `.env`! 🎉
