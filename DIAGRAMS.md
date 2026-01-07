# Scripter - Visual Architecture Diagrams

## System Overview

```
┌───────────────────────────────────────────────────────────────────┐
│                                                                   │
│                          USER                                     │
│                            │                                      │
│                            ▼                                      │
│                  ┌─────────────────┐                             │
│                  │  Web Browser    │                             │
│                  │  localhost:8501 │                             │
│                  └────────┬────────┘                             │
│                           │                                      │
└───────────────────────────┼──────────────────────────────────────┘
                            │
┌───────────────────────────┼──────────────────────────────────────┐
│                           ▼                                      │
│  ┌────────────────────────────────────────────────────────┐     │
│  │          STREAMLIT UI LAYER (app.py)                   │     │
│  │                                                         │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │     │
│  │  │ Input Forms  │  │   Response   │  │   History    │ │     │
│  │  │              │  │   Display    │  │   Viewer     │ │     │
│  │  └──────────────┘  └──────────────┘  └──────────────┘ │     │
│  └────────────────────────┬───────────────────────────────┘     │
│                           │                                      │
│                           ▼                                      │
│  ┌────────────────────────────────────────────────────────┐     │
│  │      ORCHESTRATION LAYER                               │     │
│  │      (ConversationManager)                             │     │
│  │                                                         │     │
│  │  • Validate Input                                      │     │
│  │  • Coordinate Services                                 │     │
│  │  • Handle Errors                                       │     │
│  │  • Manage Workflow                                     │     │
│  └────┬──────────────┬─────────────────┬─────────────────┘     │
│       │              │                 │                        │
│       ▼              ▼                 ▼                        │
│  ┌─────────┐  ┌──────────┐  ┌────────────────┐                │
│  │ Prompt  │  │   LLM    │  │   Database     │                │
│  │ Manager │  │ Service  │  │  Repositories  │                │
│  └────┬────┘  └────┬─────┘  └────────┬───────┘                │
│       │            │                  │                        │
│       │            │                  │                        │
│  ┌────▼──────┐ ┌──▼────────────┐ ┌───▼───────────┐            │
│  │  SQLite   │ │ OpenAI API    │ │    SQLite     │            │
│  │  (Prompts)│ │ (GPT-4)       │ │ (Conversations│            │
│  │           │ │               │ │  & Responses) │            │
│  └───────────┘ └───────────────┘ └───────────────┘            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  USER ACTION: Submit Conversation Form                          │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 1: Input Validation                                     │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  validators.validate_input()                            │ │
│  │  • Check required fields                                │ │
│  │  • Check lengths (min/max)                              │ │
│  │  • Sanitize input                                       │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────┬───────────────────────────────────────┘
                        │ Valid ✓
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 2: Save Conversation                                    │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  ConversationRepository.create()                        │ │
│  │  • Insert into conversations table                      │ │
│  │  • Return conversation_id                               │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────┬───────────────────────────────────────┘
                        │ conversation_id = 42
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 3: Get Prompt Template                                  │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  PromptManager.get_prompt_for_conversation()            │ │
│  │  • Query prompts table                                  │ │
│  │  • WHERE type = 'Negotiation' AND is_active = 1         │ │
│  │  • Return prompt template                               │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────┬───────────────────────────────────────┘
                        │ Prompt object
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 4: For Each Tone (Polite, Assertive, Neutral)          │
│  ┌──────────────────────────────────────────────────────┐    │
│  │ 4a. Format Prompt                                    │    │
│  │     PromptManager.format_prompt()                    │    │
│  │     Replace: {context}, {what_they_said}, etc.       │    │
│  └──────────────────────┬───────────────────────────────┘    │
│                         │ Formatted prompt string              │
│                         ▼                                      │
│  ┌──────────────────────────────────────────────────────┐    │
│  │ 4b. Call OpenAI API                                  │    │
│  │     LLMService.generate_response()                   │    │
│  │     ┌────────────────────────────────────────────┐   │    │
│  │     │ POST https://api.openai.com/v1/chat/...   │   │    │
│  │     │ Model: gpt-4o                              │   │    │
│  │     │ Messages: [system, user]                   │   │    │
│  │     └────────────────┬───────────────────────────┘   │    │
│  │                      │ Response text                 │    │
│  │                      ▼                               │    │
│  │     Parse response:                                  │    │
│  │     • Extract RESPONSE: section                      │    │
│  │     • Extract EXPLANATION: section                   │    │
│  └──────────────────────┬───────────────────────────────┘    │
│                         │ {response, explanation}              │
│                         ▼                                      │
│  ┌──────────────────────────────────────────────────────┐    │
│  │ 4c. Save Response                                    │    │
│  │     ResponseRepository.create()                      │    │
│  │     • conversation_id = 42                           │    │
│  │     • tone = "Polite"                                │    │
│  │     • response_text, explanation                     │    │
│  └──────────────────────────────────────────────────────┘    │
└───────────────────────┬───────────────────────────────────────┘
                        │ Repeat for each tone
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 5: Return Results                                       │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  {                                                      │ │
│  │    conversation_id: 42,                                │ │
│  │    responses: [                                        │ │
│  │      {tone: "Polite", text: "...", explanation: "..."} │ │
│  │      {tone: "Assertive", text: "...", ...}            │ │
│  │      {tone: "Neutral", text: "...", ...}              │ │
│  │    ]                                                   │ │
│  │  }                                                     │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────┬───────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────────┐
│  STEP 6: Display in UI                                        │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  • Show responses in tabs (one per tone)              │ │
│  │  • Display response text with copy button             │ │
│  │  • Show explanation in expandable section             │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────┘
```

## Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                        app.py                                │
│                     (Streamlit UI)                           │
│                                                              │
│  render_generate_page():                                    │
│    ├─ Collect user input                                    │
│    ├─ Call validators.validate_input() ──────┐              │
│    └─ Call manager.generate_responses() ─────┤              │
│                                               │              │
└───────────────────────────────────────────────┼──────────────┘
                                                │
                      ┌─────────────────────────┘
                      │
┌─────────────────────▼─────────────────────────────────────┐
│              conversation_manager.py                      │
│                                                           │
│  generate_responses():                                   │
│    ├─ conversation_repo.create() ──┐                     │
│    ├─ prompt_manager.get_prompt()  ├─────┐               │
│    └─ for each tone:                │     │               │
│        ├─ prompt_manager.format()   │     │               │
│        ├─ llm_service.generate() ───┼─────┤               │
│        └─ response_repo.create() ───┘     │               │
│                                            │               │
└────────────────────────────────────────────┼───────────────┘
                                             │
        ┌────────────┬────────────────────────┤
        │            │                        │
┌───────▼─────┐ ┌────▼────────┐ ┌────────────▼─────────┐
│PromptManager│ │ LLMService  │ │ Repositories         │
│             │ │             │ │                      │
│get_prompt() │ │generate()   │ │create()              │
│format()     │ │validate()   │ │get_by_id()           │
│             │ │             │ │get_recent()          │
└─────┬───────┘ └─────┬───────┘ └──────────┬───────────┘
      │               │                    │
      ▼               ▼                    ▼
┌─────────────┐ ┌───────────────┐ ┌──────────────────┐
│   SQLite    │ │  OpenAI API   │ │     SQLite       │
│  (Prompts)  │ │   (GPT-4)     │ │ (Conversations)  │
└─────────────┘ └───────────────┘ └──────────────────┘
```

## Database Schema Diagram

```
┌────────────────────────────────────────┐
│             prompts                    │
├────────────────────────────────────────┤
│ PK │ id                INTEGER         │
│    │ name              TEXT            │
│    │ conversation_type TEXT            │
│    │ template          TEXT            │
│    │ version           INTEGER         │
│    │ is_active         BOOLEAN         │
│    │ created_at        TIMESTAMP       │
│    │ updated_at        TIMESTAMP       │
│    │ description       TEXT            │
└────────────────────────────────────────┘
                         │
                         │ Referenced by responses.prompt_used
                         │ (soft reference, no FK)
                         │

┌────────────────────────────────────────┐
│          conversations                 │
├────────────────────────────────────────┤
│ PK │ id                INTEGER         │
│    │ conversation_type TEXT            │
│    │ context           TEXT            │
│    │ what_they_said    TEXT            │
│    │ what_you_said     TEXT (nullable) │
│    │ desired_outcome   TEXT            │
│    │ created_at        TIMESTAMP       │
└──────────────┬─────────────────────────┘
               │
               │ 1:N relationship
               │
               ▼
┌────────────────────────────────────────┐
│             responses                  │
├────────────────────────────────────────┤
│ PK │ id                INTEGER         │
│ FK │ conversation_id   INTEGER         │───┐
│    │ tone              TEXT            │   │
│    │ response_text     TEXT            │   │
│    │ explanation       TEXT            │   │
│    │ prompt_used       TEXT            │   │
│    │ model_used        TEXT            │   │
│    │ created_at        TIMESTAMP       │   │
└────────────────────────────────────────┘   │
                                             │
                   ON DELETE CASCADE ◄────────┘
```

## File Dependencies

```
app.py
├── config.py
├── database/
│   ├── __init__.py
│   ├── connection.py
│   │   └── models.py
│   └── models.py
├── services/
│   ├── __init__.py
│   ├── conversation_manager.py
│   │   ├── prompt_manager.py
│   │   ├── llm_service.py
│   │   └── database.models
│   ├── prompt_manager.py
│   │   └── database.models
│   └── llm_service.py
│       └── config.py
├── prompts/
│   ├── __init__.py
│   └── templates.py
│       └── database.models
└── utils/
    ├── __init__.py
    └── validators.py
```

## Execution Timeline

```
Time (seconds)
0.0  │  User clicks "Generate Responses"
     │
0.1  │  ┌─────────────────────────────────┐
     │  │ Input Validation (0.1s)         │
     │  └─────────────────────────────────┘
     │
0.2  │  ┌─────────────────────────────────┐
     │  │ Save Conversation (0.1s)        │
     │  └─────────────────────────────────┘
     │
0.3  │  ┌─────────────────────────────────┐
     │  │ Get Prompt Template (0.1s)      │
     │  └─────────────────────────────────┘
     │
     │  ┌──────── Tone 1: Polite ─────────┐
0.4  │  │ Format Prompt (0.1s)            │
     │  └─────────────────────────────────┘
0.5  │  ┌─────────────────────────────────┐
     │  │                                 │
2.0  │  │ OpenAI API Call (1.5s)          │
     │  │                                 │
     │  └─────────────────────────────────┘
2.1  │  ┌─────────────────────────────────┐
     │  │ Save Response (0.1s)            │
     │  └─────────────────────────────────┘
     │
     │  ┌──────── Tone 2: Assertive ──────┐
2.2  │  │ Format Prompt (0.1s)            │
     │  └─────────────────────────────────┘
2.3  │  ┌─────────────────────────────────┐
     │  │                                 │
3.8  │  │ OpenAI API Call (1.5s)          │
     │  │                                 │
     │  └─────────────────────────────────┘
3.9  │  ┌─────────────────────────────────┐
     │  │ Save Response (0.1s)            │
     │  └─────────────────────────────────┘
     │
     │  ┌──────── Tone 3: Neutral ────────┐
4.0  │  │ Format Prompt (0.1s)            │
     │  └─────────────────────────────────┘
4.1  │  ┌─────────────────────────────────┐
     │  │                                 │
5.6  │  │ OpenAI API Call (1.5s)          │
     │  │                                 │
     │  └─────────────────────────────────┘
5.7  │  ┌─────────────────────────────────┐
     │  │ Save Response (0.1s)            │
     │  └─────────────────────────────────┘
     │
5.8  │  ┌─────────────────────────────────┐
     │  │ Return & Display (0.1s)         │
     │  └─────────────────────────────────┘
     │
     │  Total: ~5.8 seconds for 3 tones
```

## Technology Stack Layers

```
┌─────────────────────────────────────────────────────┐
│                  PRESENTATION LAYER                 │
│  ┌───────────────────────────────────────────────┐  │
│  │              Streamlit 1.31.0+                │  │
│  │  • Forms & Input Widgets                      │  │
│  │  • Response Display Cards                     │  │
│  │  • Navigation & Tabs                          │  │
│  │  • Session State Management                   │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                  APPLICATION LAYER                  │
│  ┌───────────────────────────────────────────────┐  │
│  │         Python 3.9+ Business Logic            │  │
│  │  • ConversationManager (Orchestration)        │  │
│  │  • Input Validators                           │  │
│  │  • Error Handlers                             │  │
│  │  • Workflow Controllers                       │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   SERVICE LAYER                     │
│  ┌──────────────┐  ┌────────────────────────────┐  │
│  │PromptManager │  │      LLMService            │  │
│  │  • Storage   │  │  • OpenAI Client 1.12.0+   │  │
│  │  • Versioning│  │  • API Calls               │  │
│  │  • Formatting│  │  • Response Parsing        │  │
│  └──────────────┘  └────────────────────────────┘  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                     DATA LAYER                      │
│  ┌───────────────────────────────────────────────┐  │
│  │          Repository Pattern (Python)          │  │
│  │  • PromptRepository                           │  │
│  │  • ConversationRepository                     │  │
│  │  • ResponseRepository                         │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   STORAGE LAYER                     │
│  ┌───────────────────────────────────────────────┐  │
│  │             SQLite (Built-in)                 │  │
│  │  • Embedded Database                          │  │
│  │  • Local File Storage                         │  │
│  │  • ACID Transactions                          │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                   EXTERNAL SERVICES                 │
│  ┌───────────────────────────────────────────────┐  │
│  │             OpenAI API (GPT-4)                │  │
│  │  • Natural Language Processing                │  │
│  │  • Response Generation                        │  │
│  │  • Chat Completions Endpoint                  │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Deployment Diagram

```
┌────────────────────────────────────────────────────┐
│              LOCAL MACHINE (Current)               │
│                                                    │
│  ┌──────────────────────────────────────────────┐ │
│  │          Python Environment                  │ │
│  │  ┌────────────────────────────────────────┐  │ │
│  │  │       Scripter Application             │  │ │
│  │  │  • app.py (Streamlit)                  │  │ │
│  │  │  • services/                           │  │ │
│  │  │  • database/                           │  │ │
│  │  └────────────────────────────────────────┘  │ │
│  │                      │                       │ │
│  │                      ├─► SQLite DB (local)   │ │
│  │                      │                       │ │
│  │                      └─► .env (local)        │ │
│  └──────────────────────┬───────────────────────┘ │
│                         │                         │
└─────────────────────────┼─────────────────────────┘
                          │
                          │ HTTP Request
                          │
                          ▼
               ┌──────────────────┐
               │   OpenAI API     │
               │  api.openai.com  │
               └──────────────────┘
```

## Future Architecture (Phase 2+)

```
┌──────────────────────────────────────────────────────┐
│                   MOBILE CLIENT                      │
│             (React Native - Phase 5)                 │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼ REST API
┌──────────────────────────────────────────────────────┐
│                  API GATEWAY                         │
│                (FastAPI - Phase 5)                   │
│  • Authentication  • Rate Limiting  • Routing        │
└────────────────────┬─────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
┌──────────────┐ ┌──────────┐ ┌──────────────┐
│   Speech     │ │  Core    │ │  Analytics   │
│   Service    │ │  Service │ │  Service     │
│  (Phase 2)   │ │ (Current)│ │  (Phase 6)   │
└──────────────┘ └──────────┘ └──────────────┘
        │            │            │
        └────────────┼────────────┘
                     │
                     ▼
          ┌──────────────────┐
          │   PostgreSQL     │
          │   (Phase 5)      │
          └──────────────────┘
```

---

*These diagrams represent the complete Scripter architecture.*
*Generated: January 2026*
