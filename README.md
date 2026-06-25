# Multi-Capability AI Assistant

A Python-based AI assistant that combines chat, email writing, text summarization, and multiple tools — built for the Agentic AI Bootcamp (atomcamp) Session 2 Assignment.

## What It Does

This assistant intelligently routes your requests to the right capability:

| Capability | What it does |
|---|---|
| ✉️ Email Writer | Writes professional emails, can research topics before writing |
| 📝 Smart Summarizer | Summarizes text with word count analytics |
| 💬 Chat Assistant | Answers questions with full conversation memory |

Plus 4 built-in tools: **Calculator**, **Web Search**, **Data Analyzer**, **Weather**.

## Installation

```bash
# 1. Clone or download the project
cd multi-capability-ai-assistant

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

```bash
python assistant.py
```

Then type naturally:

```
You: write email to my team about the Q3 results
You: summarize: Artificial intelligence is transforming industries...
You: what's the weather in Lahore?
You: calculate 15% of 5000
You: help
You: quit
```

## Capabilities

### ✉️ Enhanced Email Writer (with Research)
Triggered by keywords: `email`, `write to`, `compose`, `draft email`

- Takes a description of the email needed
- Optionally researches the topic using web search before writing
- Supports different tones (professional, friendly, casual)
- Returns a complete email with subject line, greeting, body, and closing

**Example:**
```
You: write email to the team about upcoming AI training session
```

### 📝 Smart Summarizer (with Analytics)
Triggered by keywords: `summarize`, `summary`, `tldr`, `shorten`

- Accepts multi-line text input
- Generates a concise summary (short/medium/detailed styles)
- Shows word count reduction statistics
- Displays original vs summary word counts

**Example:**
```
You: summarize: [paste your text here]
```

### 💬 Chat Assistant (with Memory)
Handles all other requests

- Maintains full conversation history across turns
- Can answer follow-up questions
- Automatically uses tools when needed
- Type `clear` to reset memory

**Example:**
```
You: What is machine learning?
You: Can you give me an example?   ← remembers context
```

## Tools

| Tool | Description | Example |
|---|---|---|
| 🧮 Calculator | Math calculations | "What is 15% of 2500?" |
| 🔍 Web Search | Search for information | "Search for AI trends" |
| 📊 Data Analyzer | Stats on number lists | "Average of [85, 90, 78, 92]" |
| 🌤️ Weather | Current weather by city | "Weather in Lahore?" |

## Commands

| Command | Action |
|---|---|
| `help` | Show help menu |
| `clear` | Clear chat history |
| `quit` | Exit the assistant |

## File Structure

```
multi-capability-ai-assistant/
├── assistant.py       # Main program
├── README.md          # This file
├── requirements.txt   # Dependencies
├── .env.example       # API key template
└── examples.txt       # Example interactions
```

## Example Interactions

See `examples.txt` for full example interactions.
