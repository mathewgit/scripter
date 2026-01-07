# Scripter - System Architecture & Design Document

## Executive Summary

**Scripter** is an AI-powered conversation assistant designed to help users navigate real-life conversations by generating contextual, natural response scripts. This document outlines the complete system architecture, database schema, API flows, security practices, and technical implementation.

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Technology Stack](#technology-stack)
3. [Database Schema](#database-schema)
4. [Component Design](#component-design)
5. [API Flow](#api-flow)
6. [Security & Privacy](#security--privacy)
7. [Prompt Management Strategy](#prompt-management-strategy)
8. [Future Extensibility](#future-extensibility)

---

## System Architecture

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     USER INTERFACE LAYER                      │
│                      (Streamlit App)                          │
│  • Input Forms          • Response Display                    │
│  • History Viewer       • Configuration                       │
└────────────────────────┬─────────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────────┐
│                  APPLICATION LAYER                            │
│                (Conversation Manager)                         │
│  • Request Orchestration  • Business Logic                    │
│  • Validation             • Error Handling                    │
└─────┬──────────────┬─────────────────┬───────────────────────┘
      │              │                 │
┌─────▼──────┐  ┌───▼────────────┐  ┌─▼─────────────────────┐
│   Prompt   │  │   LLM Service  │  │   Storage Layer       │
│  Manager   │  │   (OpenAI)     │  │   (SQLite)            │
├────────────┤  ├────────────────┤  ├───────────────────────┤
│ • Retrieve │  │ • API Calls    │  │ • Conversations       │
│ • Version  │  │ • Parse        │  │ • Responses           │
│ • Format   │  │ • Validate     │  │ • Prompts             │
└────────────┘  └────────────────┘  └───────────────────────┘
```

### Layer Responsibilities

#### 1. UI Layer (Streamlit)
- **Purpose**: User interaction and display
- **Responsibilities**:
  - Collect user input (context, conversation type, desired outcome)
  - Display generated responses with explanations
  - Show conversation history
  - Handle user navigation and preferences
- **Files**: `app.py`

#### 2. Application Layer (Orchestration)
- **Purpose**: Business logic and coordination
- **Responsibilities**:
  - Validate input
  - Orchestrate workflow between components
  - Handle errors and edge cases
  - Manage conversation lifecycle
- **Files**: `services/conversation_manager.py`, `utils/validators.py`

#### 3. Prompt Management Layer
- **Purpose**: Manage versioned prompt templates
- **Responsibilities**:
  - Store and retrieve prompt templates
  - Version control for prompts
  - Format prompts with conversation context
  - Select appropriate prompt for conversation type
- **Files**: `services/prompt_manager.py`, `prompts/templates.py`

#### 4. LLM Integration Layer
- **Purpose**: Interface with OpenAI API
- **Responsibilities**:
  - Make API calls to OpenAI
  - Parse and validate LLM responses
  - Handle API errors and retries
  - Manage rate limiting
- **Files**: `services/llm_service.py`

#### 5. Storage Layer (SQLite)
- **Purpose**: Persist data locally
- **Responsibilities**:
  - Store conversations and responses
  - Store versioned prompts
  - Provide data retrieval and queries
  - Maintain data integrity
- **Files**: `database/models.py`, `database/connection.py`

---

## Technology Stack

### Core Technologies

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| **Frontend** | Streamlit | 1.31.0+ | Rapid development, Python-native, excellent for data apps |
| **Backend** | Python | 3.9+ | Rich ecosystem, excellent AI/ML libraries |
| **Database** | SQLite | Built-in | Embedded, zero-config, perfect for local storage |
| **LLM** | OpenAI API | Latest | State-of-the-art language understanding |
| **Config** | python-dotenv | 1.0.0+ | Secure environment variable management |

### Key Python Packages

```
streamlit>=1.31.0       # Web UI framework
openai>=1.12.0          # OpenAI API client
python-dotenv>=1.0.0    # Environment variable management
pydantic>=2.6.0         # Data validation (future use)
```

---

## Database Schema

### Schema Design Principles

1. **Normalization**: Separate concerns (prompts, conversations, responses)
2. **Versioning**: Support prompt evolution without losing history
3. **Referential Integrity**: Foreign keys maintain data consistency
4. **Indexing**: Optimize common query patterns
5. **Timestamps**: Track creation and modification times

### Tables

#### 1. `prompts` Table

Stores versioned prompt templates for different conversation types.

```sql
CREATE TABLE prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,                     -- Unique identifier (e.g., "friendly_discussion_v1")
    conversation_type TEXT NOT NULL,        -- Type of conversation
    template TEXT NOT NULL,                 -- Prompt template with placeholders
    version INTEGER NOT NULL DEFAULT 1,     -- Version number
    is_active BOOLEAN NOT NULL DEFAULT 1,   -- Only one active version per name
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT,                       -- Human-readable description
    UNIQUE(name, version)                   -- Prevent duplicate versions
);

-- Indexes for performance
CREATE INDEX idx_prompts_type ON prompts(conversation_type, is_active);
CREATE INDEX idx_prompts_active ON prompts(is_active);
```

**Key Features**:
- **Versioning**: Multiple versions of same prompt, only one active
- **Type Mapping**: Each prompt maps to a conversation type
- **Template Storage**: Stores prompt with `{placeholder}` syntax
- **Soft Activation**: Can deactivate without deleting

#### 2. `conversations` Table

Stores each conversation session with user input.

```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_type TEXT NOT NULL,        -- Type of conversation
    context TEXT NOT NULL,                  -- Background context
    what_they_said TEXT NOT NULL,           -- Other person's statement
    what_you_said TEXT,                     -- Your previous responses (optional)
    desired_outcome TEXT NOT NULL,          -- What you want to achieve
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for queries
CREATE INDEX idx_conversations_type ON conversations(conversation_type);
CREATE INDEX idx_conversations_date ON conversations(created_at);
```

**Key Features**:
- **Complete Context**: Stores all input parameters
- **Optional History**: `what_you_said` can be null for first response
- **Queryable**: Indexed by type and date for history retrieval

#### 3. `responses` Table

Stores generated responses linked to conversations.

```sql
CREATE TABLE responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,       -- Links to parent conversation
    tone TEXT NOT NULL,                     -- Response tone (polite, assertive, etc.)
    response_text TEXT NOT NULL,            -- Generated response script
    explanation TEXT NOT NULL,              -- Why this response works
    prompt_used TEXT,                       -- Prompt name used for generation
    model_used TEXT,                        -- LLM model used
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

-- Index for conversation lookup
CREATE INDEX idx_responses_conversation ON responses(conversation_id);
```

**Key Features**:
- **Multiple Responses**: One conversation can have multiple tone variants
- **Traceability**: Tracks which prompt and model generated the response
- **Cascade Delete**: Responses deleted when conversation is deleted
- **Explanation Storage**: Preserves reasoning for learning

### Entity Relationship Diagram

```
┌─────────────────┐
│    prompts      │
├─────────────────┤
│ id (PK)         │
│ name            │
│ conversation_   │
│   type          │
│ template        │
│ version         │
│ is_active       │
│ created_at      │
│ updated_at      │
│ description     │
└─────────────────┘

┌─────────────────┐         ┌─────────────────┐
│ conversations   │         │   responses     │
├─────────────────┤         ├─────────────────┤
│ id (PK)         │◄───────┤ id (PK)         │
│ conversation_   │   1:N  │ conversation_id │
│   type          │         │   (FK)          │
│ context         │         │ tone            │
│ what_they_said  │         │ response_text   │
│ what_you_said   │         │ explanation     │
│ desired_outcome │         │ prompt_used     │
│ created_at      │         │ model_used      │
└─────────────────┘         │ created_at      │
                            └─────────────────┘
```

---

## Component Design

### 1. Configuration Management (`config.py`)

**Purpose**: Centralized configuration with validation.

```python
class Config:
    OPENAI_API_KEY      # From environment
    OPENAI_MODEL        # Model selection
    DATABASE_PATH       # SQLite location
    CONVERSATION_TYPES  # Available types
    RESPONSE_TONES      # Available tones
    
    @classmethod
    def validate()      # Validate configuration
```

**Design Decisions**:
- Environment-based configuration (12-factor app)
- Validation at startup
- Type-safe constants
- Easy to extend

### 2. Database Layer

#### `database/models.py`

**Purpose**: Data models and repository pattern.

```python
@dataclass
class Prompt:
    # Prompt model with versioning
    
@dataclass
class Conversation:
    # Conversation model
    
@dataclass
class Response:
    # Response model

class PromptRepository:
    create()                    # Create new prompt
    get_active_by_type()        # Get active prompt for type
    get_versions()              # Get all versions
    update()                    # Update prompt
    deactivate()                # Deactivate prompt

class ConversationRepository:
    create()                    # Save conversation
    get_by_id()                 # Retrieve by ID
    get_recent()                # Get recent conversations
    get_by_type()               # Filter by type

class ResponseRepository:
    create()                    # Save response
    get_by_conversation()       # Get all responses for conversation
```

**Design Patterns**:
- **Repository Pattern**: Abstracts data access
- **Dataclasses**: Clean, typed models
- **Single Responsibility**: Each repository handles one entity

#### `database/connection.py`

**Purpose**: Connection management and initialization.

```python
get_connection()        # Singleton connection
init_database()         # Create schema and seed data
close_connection()      # Clean shutdown
```

### 3. Prompt Management (`services/prompt_manager.py`)

**Purpose**: Manage prompt lifecycle and formatting.

```python
class PromptManager:
    get_prompt_for_conversation()   # Get active prompt
    format_prompt()                 # Fill template with context
    create_new_version()            # Version control
    update_prompt()                 # Edit existing
    get_prompt_versions()           # Version history
```

**Key Features**:
- **Template Formatting**: Replaces `{placeholders}` with actual values
- **Version Management**: Creates new versions, deactivates old
- **Type Mapping**: Matches conversation types to prompts

### 4. LLM Service (`services/llm_service.py`)

**Purpose**: OpenAI API integration.

```python
class LLMService:
    generate_response()     # Call OpenAI API
    _parse_response()       # Extract RESPONSE/EXPLANATION
    validate_api_key()      # Test API connection
```

**Error Handling**:
- API failures with clear messages
- Response parsing with fallback
- Token management
- Rate limiting (future)

### 5. Conversation Manager (`services/conversation_manager.py`)

**Purpose**: Orchestrate the complete workflow.

```python
class ConversationManager:
    generate_responses()            # Main workflow
    get_conversation_history()      # Retrieve history
    get_conversation_by_id()        # Get specific conversation
```

**Workflow**:
1. Save conversation to database
2. Get appropriate prompt template
3. For each tone:
   - Format prompt with context
   - Call LLM service
   - Parse response
   - Save to database
4. Return all responses

---

## API Flow

### Complete Request Flow

```
User Input
    │
    ├─► [1] Streamlit Form Submission
    │       └─► Collect: type, context, what_they_said, 
    │                    what_you_said, desired_outcome, tones
    │
    ├─► [2] Input Validation
    │       └─► utils.validators.validate_input()
    │       └─► Check required fields, length limits
    │
    ├─► [3] ConversationManager.generate_responses()
    │       │
    │       ├─► [3a] Save Conversation
    │       │       └─► ConversationRepository.create()
    │       │       └─► Returns conversation_id
    │       │
    │       ├─► [3b] Get Prompt Template
    │       │       └─► PromptManager.get_prompt_for_conversation()
    │       │       └─► Returns active prompt for type
    │       │
    │       └─► [3c] For Each Tone:
    │               │
    │               ├─► Format Prompt
    │               │   └─► PromptManager.format_prompt()
    │               │   └─► Replace {placeholders} with values
    │               │
    │               ├─► Call LLM
    │               │   └─► LLMService.generate_response()
    │               │   └─► OpenAI API call
    │               │   └─► Parse response/explanation
    │               │
    │               └─► Save Response
    │                   └─► ResponseRepository.create()
    │                   └─► Link to conversation_id
    │
    └─► [4] Return Results to UI
            └─► Display response cards
            └─► Show explanations
            └─► Enable copy functionality
```

### Detailed Flow Diagram

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │ Fills form
       ▼
┌─────────────────────────────┐
│   Streamlit UI (app.py)     │
│   • Collect inputs          │
│   • Validate form           │
└──────┬──────────────────────┘
       │ submit_form()
       ▼
┌────────────────────────────────────┐
│   validators.validate_input()      │
│   • Check required fields          │
│   • Check length constraints       │
└──────┬─────────────────────────────┘
       │ valid=True
       ▼
┌────────────────────────────────────────────────┐
│   ConversationManager.generate_responses()     │
│                                                │
│   Step 1: Save conversation                    │
│   ┌───────────────────────────────┐            │
│   │ ConversationRepository        │            │
│   │   .create(conversation)       │            │
│   └─────────┬─────────────────────┘            │
│             │ Returns: conversation_id         │
│             ▼                                  │
│   Step 2: Get prompt template                  │
│   ┌───────────────────────────────┐            │
│   │ PromptManager                 │            │
│   │   .get_prompt_for_            │            │
│   │    conversation(type)         │            │
│   └─────────┬─────────────────────┘            │
│             │ Returns: Prompt object           │
│             ▼                                  │
│   Step 3: For each tone in [Polite,           │
│             Assertive, Neutral]:               │
│   ┌────────────────────────────────────┐       │
│   │ a) Format prompt                   │       │
│   │    PromptManager.format_prompt()   │       │
│   │                                    │       │
│   │ b) Generate response               │       │
│   │    LLMService.generate_response()  │       │
│   │    ┌─────────────────────┐         │       │
│   │    │ OpenAI API Call     │         │       │
│   │    │ • Send formatted    │         │       │
│   │    │   prompt            │         │       │
│   │    │ • Receive response  │         │       │
│   │    └──────┬──────────────┘         │       │
│   │           │ Returns: response_text │       │
│   │           │          explanation   │       │
│   │           ▼                        │       │
│   │ c) Save response                   │       │
│   │    ResponseRepository.create()     │       │
│   └────────────────────────────────────┘       │
│                                                │
│   Returns: {                                   │
│     conversation_id: int,                      │
│     responses: [                               │
│       {tone, response_text, explanation},      │
│       ...                                      │
│     ]                                          │
│   }                                            │
└──────┬─────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│   Streamlit UI              │
│   • Display responses       │
│   • Show explanations       │
│   • Enable copy             │
└─────────────────────────────┘
```

---

## Security & Privacy

### 1. API Key Security

**Problem**: OpenAI API keys must never be exposed in code or version control.

**Solution**:
- Store keys in `.env` file (gitignored)
- Load via `python-dotenv`
- Validate at startup
- Never log or display keys

```python
# config.py
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# .gitignore
.env
```

### 2. Data Privacy

**Problem**: Conversation data may be sensitive.

**Solution**:
- **Local Storage**: SQLite database stays on user's machine
- **No External Sharing**: Only sent to OpenAI (per their terms)
- **User Control**: Users can delete conversations
- **No Telemetry**: No analytics or tracking

### 3. Input Validation

**Problem**: Malicious or malformed input could cause issues.

**Solution**:
- Validate all inputs before processing
- Enforce length limits (prevent excessive token usage)
- Sanitize inputs (prevent injection attacks)
- Clear error messages

```python
# utils/validators.py
def validate_input(...):
    # Check required fields
    # Check minimum lengths
    # Check maximum lengths (cost control)
    # Return (is_valid, error_message)
```

### 4. Error Handling

**Problem**: API failures, network issues, or parsing errors.

**Solution**:
- Try-catch blocks around external calls
- User-friendly error messages
- Graceful degradation
- Logging for debugging

### 5. Rate Limiting & Cost Control

**Current**: User controls by limiting tone variants (1-3 recommended)

**Future Enhancements**:
- Track API usage per session
- Warn when approaching limits
- Cache similar requests
- Implement exponential backoff

---

## Prompt Management Strategy

### Versioning Strategy

**Goal**: Allow prompt evolution without breaking existing functionality.

**Implementation**:

1. **Version Numbers**: Each prompt has an integer version (1, 2, 3...)
2. **Active Flag**: Only one version per prompt name is active
3. **Name Convention**: `{type}_v{version}` (e.g., `friendly_discussion_v1`)
4. **History Preservation**: Old versions never deleted

**Workflow**:

```python
# Create new version
1. Get existing versions for name
2. Calculate next_version = max(versions) + 1
3. Deactivate all old versions
4. Create new version with is_active=True
5. Save to database
```

**Benefits**:
- A/B testing of prompts
- Rollback capability
- Audit trail of changes
- No data loss

### Template System

**Format**: Python string formatting with named placeholders

```python
template = """
You are a conversation assistant.

CONTEXT: {context}
WHAT THEY SAID: {what_they_said}
WHAT YOU SAID: {what_you_said}
DESIRED OUTCOME: {desired_outcome}
TONE: {tone}

Generate a response...
"""

# Usage
formatted = template.format(
    context="...",
    what_they_said="...",
    ...
)
```

**Advantages**:
- Simple and readable
- Type-safe
- No external dependencies
- Easy to test

### Prompt Categories

Each conversation type has a specialized prompt optimized for that context:

| Type | Focus | Key Instructions |
|------|-------|------------------|
| **Friendly Discussion** | Rapport, warmth | Acknowledge, maintain warmth, be natural |
| **Conflict Resolution** | De-escalation | Validate feelings, take responsibility, propose solutions |
| **Negotiation** | Strategic positioning | Present value, seek mutual benefit, maintain leverage |
| **Clarification** | Understanding | Ask clear questions, demonstrate listening |
| **Persuasion** | Influence | Acknowledge perspective, present reasons, use techniques |
| **Professional Meeting** | Competence | Business-appropriate, clear, concise, confident |
| **Difficult Conversation** | Emotional intelligence | Show empathy, balance honesty and sensitivity |
| **Personal Conversation** | Authenticity | Be genuine, express feelings, respect boundaries |

---

## Future Extensibility

### Phase 2: Speech Input

**Design Consideration**: Modular architecture allows adding speech module.

```
┌──────────────┐
│ Speech Input │──► Speech-to-Text ──► Text Processing
│   Module     │                        (existing)
└──────────────┘
```

**Implementation**:
- Add `services/speech_service.py`
- Use Web Speech API or Whisper
- Convert audio → text → existing pipeline
- No changes to core logic needed

### Phase 3: Tone Detection

**Design Consideration**: Analyze emotional tone from text or audio.

```
User Input ──► Tone Detector ──► Conversation Manager
                     │
                     └──► Adjust prompt based on detected tone
```

**Implementation**:
- Add `services/tone_analyzer.py`
- Use sentiment analysis or audio features
- Inject tone context into prompts
- Minimal changes to existing code

### Phase 4: Real-time Assistance

**Design Consideration**: Live conversation monitoring.

```
Live Audio ──► Real-time Transcription ──► Continuous Analysis
    │                                           │
    └──► Display ◄──── Response Suggestions ◄──┘
```

**Implementation**:
- WebSocket for real-time communication
- Streaming API calls
- Background processing
- Separate from batch processing (existing)

### Phase 5: Mobile App

**Design Consideration**: Backend already API-ready.

```
Mobile App (React Native) ──► REST API ──► Existing Backend
                                │
                                └──► Python Backend (FastAPI)
                                        └──► ConversationManager
```

**Implementation**:
- Add FastAPI REST API layer
- Expose ConversationManager methods
- Mobile app consumes API
- No core logic changes

---

## Performance Considerations

### Database Optimization

1. **Indexing**: Key columns indexed for fast queries
2. **Connection Pooling**: Singleton connection pattern
3. **Lazy Loading**: Load responses only when needed
4. **Pagination**: Limit query results (default 10)

### API Efficiency

1. **Parallel Generation**: Could parallelize multiple tones (future)
2. **Caching**: Cache similar prompts (future)
3. **Token Management**: Limit input/output tokens
4. **Timeout Handling**: Set reasonable timeouts

### UI Responsiveness

1. **Streaming**: Streamlit auto-updates
2. **Spinners**: Show progress during API calls
3. **Error Boundaries**: Graceful error handling
4. **Session State**: Maintain state across reruns

---

## Testing Strategy

### Unit Tests (Future)

```python
# tests/test_prompt_manager.py
def test_format_prompt():
    # Test template formatting
    
def test_version_increment():
    # Test versioning logic

# tests/test_llm_service.py
def test_parse_response():
    # Test response parsing
    
def test_api_error_handling():
    # Test error scenarios

# tests/test_validators.py
def test_input_validation():
    # Test validation rules
```

### Integration Tests (Future)

```python
# tests/test_integration.py
def test_end_to_end_flow():
    # Test complete workflow
    
def test_database_operations():
    # Test CRUD operations
```

### Manual Testing Checklist

- [ ] API key validation
- [ ] Database initialization
- [ ] Prompt retrieval
- [ ] Response generation
- [ ] Response parsing
- [ ] History viewing
- [ ] Error handling
- [ ] Input validation

---

## Deployment Considerations

### Local Deployment (Current)

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with API key

# Run application
streamlit run app.py
```

### Docker Deployment (Future)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py"]
```

### Cloud Deployment (Future)

- **Streamlit Cloud**: Native Streamlit hosting
- **Heroku**: Easy Python app deployment
- **AWS/GCP**: Full control, scalable
- **DigitalOcean**: Simple VM hosting

---

## Conclusion

Scripter is built with a clean, modular architecture that separates concerns and enables future extensions. The system is production-ready for Phase 1 (text-only) and designed to accommodate speech input, real-time assistance, and mobile apps in future phases.

**Key Strengths**:
- ✅ Modular, extensible architecture
- ✅ Proper separation of concerns
- ✅ Version-controlled prompts
- ✅ Secure API key management
- ✅ Local data privacy
- ✅ Clean, documented code
- ✅ Ready for production use

**Next Steps**:
1. Deploy and test with real conversations
2. Gather user feedback on response quality
3. Refine prompt templates based on usage
4. Plan Phase 2 features (speech input)
5. Consider adding analytics dashboard
