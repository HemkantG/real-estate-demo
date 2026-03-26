# LuxeEstates AI — Conversational Property Matching Agent

> 🏆 **Exhibition-grade demo** of a lifestyle-aware AI sales agent powered by LangGraph + Llama 3.2

## ✨ What Makes This Special

**Tell the AI about your life, not your search criteria.**

> "I love playing tennis, my wife is spiritual, and my son goes to school nearby."

The AI agent **Nadia** will:
1. 🧠 **Analyze your lifestyle** — maps tennis → tennis courts, spiritual → temples, school → nearby schools
2. 🏠 **Match properties by proximity** — scores each project by how close these amenities are (using GPS + haversine)
3. 📊 **Present ranked matches** — with match scores, reasons, and nearby amenity distances
4. 📅 **Book a real appointment** — with an actual sales agent from the calendar system

## 🏗 Architecture

```
realestate-ai-demo/
├── packages/
│   ├── backend/           # Python FastAPI + LangGraph
│   │   ├── agent/         # 🧠 The Brain
│   │   │   ├── graph.py         # LangGraph state machine
│   │   │   ├── state.py         # Conversation stages + state
│   │   │   ├── nodes/           # 11 graph nodes
│   │   │   ├── tools/           # LangChain tools (inventory, calendar, leads)
│   │   │   └── prompts/         # System + stage prompts
│   │   ├── api/routes/    # REST + WebSocket endpoints
│   │   ├── db/            # SQLAlchemy async (SQLite)
│   │   ├── knowledge/     # ChromaDB RAG vector store
│   │   └── services/      # STT (Whisper) + TTS (ElevenLabs)
│   │
│   └── frontend/          # Next.js 15 + Tailwind + Framer Motion
│       ├── app/           # Pages (landing, dashboard)
│       ├── components/
│       │   ├── agent/     # ✨ Chat widget (the star)
│       │   └── landing/   # Property website
│       └── hooks/         # WebSocket + audio hooks
```

## 🚀 Quick Start

```bash
# 1. Make sure Ollama is running with llama3.2
ollama pull llama3.2
ollama serve

# 2. Start everything
chmod +x start.sh
./start.sh
```

Then open **http://localhost:3000** and click "Talk to Nadia" ✨

## 🧠 Conversation Flow

```
GREETING → DISCOVERY → LIFESTYLE_ANALYSIS → PROPERTY_MATCHING
    ↓          ↓              ↓                    ↓
 "Hello!"  "Tell me     "Maps tennis →        "Scores each
           about your   tennis_court,         project by
            life..."    spiritual →           GPS proximity"
                        temple..."
                              ↓
                    PROPERTY_PRESENTATION → APPOINTMENT_OFFER
                              ↓                    ↓
                    "Here are your          "Book with
                     top matches..."        Priya at 10am?"
                                                   ↓
                                           BOOKING_CONFIRMATION
                                                   ↓
                                           LEAD_CAPTURE → CLOSING
```

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Ollama Llama 3.2 (local) |
| Agent Framework | LangGraph + LangChain |
| Tracing | LangSmith |
| Backend | FastAPI (async) |
| Database | SQLite + SQLAlchemy async |
| Vector Store | ChromaDB |
| STT | Faster Whisper |
| TTS | ElevenLabs |
| Frontend | Next.js 15 + Tailwind CSS + Framer Motion |
| Transport | WebSocket (real-time) |

## 📊 Dashboard

Visit **http://localhost:3000/dashboard** to see:
- Real-time agent stats
- Lead tracking
- Booking management
- Conversation analytics

## 🎤 Voice Mode

Click the microphone icon in the chat widget to speak instead of type.
The agent uses Faster Whisper for speech-to-text and can optionally respond with ElevenLabs TTS.

## 🏘 Seed Data

3 premium Pune properties pre-loaded:
- **Skyline Residency** — Luxury, Hinjewadi (₹72L - ₹3.5Cr)
- **Green Valley Heights** — Nature-focused, Baner (₹55L - ₹1.8Cr)  
- **TechPark Towers** — Modern compact, Hinjewadi (₹35L - ₹95L)

Each with real GPS coordinates for nearby amenities (tennis courts, temples, schools, hospitals, etc.)

---

*Built for international exhibition — showcasing the future of conversational AI in real estate* 🌍
