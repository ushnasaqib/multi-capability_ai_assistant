"""
Multi-Capability AI Assistant
Agentic AI Bootcamp - atomcamp Assignment
"""

from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# Initialize OpenAI client
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("❌ OPENAI_API_KEY not found. Please check your .env file.")

client = OpenAI(api_key=OPENAI_API_KEY)
print("✅ Setup complete!")


# ─────────────────────────────────────────────
# TOOLS
# ─────────────────────────────────────────────

def calculate(expression):
    """Calculator tool - performs mathematical calculations."""
    try:
        result = eval(expression)
        return json.dumps({"result": result})
    except Exception as e:
        return json.dumps({"error": f"Invalid expression: {e}"})


def web_search(query):
    """Web search tool - returns mock search results."""
    results = {
        "ai trends": "Latest AI: Advanced reasoning, multimodal models, AI agents.",
        "technology": "Tech news: AI adoption accelerating across all industries.",
        "email tips": "Email tips: Clear subject line, concise body, strong CTA.",
        "python": "Python 3.12 released with improved performance and new features.",
        "business": "Business trends: Remote work, AI automation, sustainability focus.",
    }
    for keyword in results:
        if keyword in query.lower():
            return json.dumps({"results": results[keyword]})
    return json.dumps({"results": f"Search results for: {query} - General information available."})


def analyze_data(data_string, operation):
    """Data analyzer tool - performs statistical operations on lists of numbers."""
    try:
        data = json.loads(data_string)
        if not isinstance(data, list) or not data:
            return json.dumps({"error": "Please provide a non-empty list of numbers."})
        if operation == "sum":
            result = sum(data)
        elif operation == "average":
            result = sum(data) / len(data)
        elif operation == "max":
            result = max(data)
        elif operation == "min":
            result = min(data)
        else:
            return json.dumps({"error": f"Unknown operation: {operation}"})
        return json.dumps({"result": result, "operation": operation, "data_count": len(data)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def get_weather(location):
    """Weather tool - returns mock weather data for a given location."""
    weather_data = {
        "lahore": "Warm, 32°C, Partly cloudy",
        "karachi": "Humid, 30°C, Overcast",
        "islamabad": "Pleasant, 25°C, Sunny",
        "multan": "Hot, 38°C, Sunny",
        "london": "Cool, 14°C, Rainy",
        "new york": "Mild, 20°C, Partly cloudy",
        "dubai": "Hot, 40°C, Sunny",
    }
    result = weather_data.get(location.lower(), "Weather data not available for this location.")
    return json.dumps({"location": location, "weather": result})


# ─────────────────────────────────────────────
# TOOL SCHEMAS
# ─────────────────────────────────────────────

calculator_tool = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "Perform mathematical calculations. Use for any math operations.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math expression, e.g. '15 * 0.20'"}
            },
            "required": ["expression"]
        }
    }
}

web_search_tool = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Search the web for current information.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"]
        }
    }
}

data_analyzer_tool = {
    "type": "function",
    "function": {
        "name": "analyze_data",
        "description": "Analyze a list of numbers with sum, average, max, or min.",
        "parameters": {
            "type": "object",
            "properties": {
                "data_string": {"type": "string", "description": "JSON array of numbers, e.g. '[10, 20, 30]'"},
                "operation": {"type": "string", "enum": ["sum", "average", "max", "min"]}
            },
            "required": ["data_string", "operation"]
        }
    }
}

weather_tool = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City name"}
            },
            "required": ["location"]
        }
    }
}

ALL_TOOLS = [calculator_tool, web_search_tool, data_analyzer_tool, weather_tool]
ALL_FUNCTIONS = {
    "calculate": calculate,
    "web_search": web_search,
    "analyze_data": analyze_data,
    "get_weather": get_weather,
}

print("✅ Tools loaded!")


# ─────────────────────────────────────────────
# CAPABILITY 1: ENHANCED EMAIL WRITER
# ─────────────────────────────────────────────

class EnhancedEmailWriter:
    """Writes professional emails, with optional web research."""

    def __init__(self):
        self.tools = [web_search_tool]
        self.functions = {"web_search": web_search}

    def write(self, description, tone="professional"):
        if not description.strip():
            return "❌ Please provide a description for the email."

        print(f"\n📧 Writing email: {description}")
        print(f"   Tone: {tone}\n")

        system_prompt = f"""You are a professional email writer.
Write in a {tone} tone.
If you need current information to write a better email, use web_search.
Always include: Subject line, greeting, body, and closing."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Write an email about: {description}"}
        ]

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                tools=self.tools
            )

            response_message = response.choices[0].message

            # Handle tool calls (research)
            if response_message.tool_calls:
                messages.append(response_message)
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    print(f"🔍 Researching: {function_args.get('query', '')}")
                    result = self.functions[function_name](**function_args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                final_response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages
                )
                return final_response.choices[0].message.content

            # Direct response
            if response_message.content:
                return response_message.content

            # Fallback if content is None
            follow_up = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"Write a {tone} email."},
                    {"role": "user", "content": f"Write an email about: {description}"}
                ]
            )
            return follow_up.choices[0].message.content

        except Exception as e:
            return f"❌ Error writing email: {e}"


# ─────────────────────────────────────────────
# CAPABILITY 2: SMART SUMMARIZER
# ─────────────────────────────────────────────

class SmartSummarizer:
    """Summarizes text with word count analytics."""

    def summarize(self, text, style="short"):
        if not text.strip():
            return "❌ Please provide some text to summarize."

        styles = {
            "short": "1-2 sentences",
            "medium": "a paragraph (3-4 sentences)",
            "detailed": "multiple paragraphs with key points"
        }

        if style not in styles:
            style = "short"

        print(f"\n📝 Summarizing ({style} style)...\n")

        word_count = len(text.split())
        sentence_count = text.count('.') + text.count('!') + text.count('?')

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"Summarize the following text in {styles[style]}."},
                    {"role": "user", "content": f"Summarize:\n{text}"}
                ],
                temperature=0.3
            )

            summary = response.choices[0].message.content
            summary_words = len(summary.split())
            reduction = ((word_count - summary_words) / word_count * 100) if word_count > 0 else 0

            output = (
                f"\n{'=' * 60}\n"
                f"📊 SUMMARY ANALYTICS\n"
                f"{'=' * 60}\n"
                f"  Original : {word_count} words, ~{sentence_count} sentences\n"
                f"  Summary  : {summary_words} words\n"
                f"  Reduction: {reduction:.1f}%\n"
                f"  Style    : {style.title()}\n"
                f"{'-' * 60}\n"
                f"SUMMARY\n"
                f"{'-' * 60}\n"
                f"{summary}\n"
                f"{'=' * 60}"
            )
            return output

        except Exception as e:
            return f"❌ Error summarizing text: {e}"


# ─────────────────────────────────────────────
# CAPABILITY 3: CHAT ASSISTANT (with Memory)
# ─────────────────────────────────────────────

class ChatAssistant:
    """Chat assistant that remembers conversation history."""

    def __init__(self):
        self.history = []
        self.system_prompt = """You are a helpful, friendly AI assistant.
You remember the conversation and can answer follow-up questions.
You can also use tools like calculator, web search, data analyzer, and weather."""

    def chat(self, user_input):
        if not user_input.strip():
            return "❌ Please enter a message."

        self.history.append({"role": "user", "content": user_input})

        messages = [{"role": "system", "content": self.system_prompt}] + self.history

        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                tools=ALL_TOOLS
            )

            response_message = response.choices[0].message

            # Handle tool calls
            if response_message.tool_calls:
                messages.append(response_message)
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    print(f"🔧 Using {function_name}...")
                    result = ALL_FUNCTIONS[function_name](**function_args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                final_response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages
                )
                reply = final_response.choices[0].message.content
            else:
                reply = response_message.content or "I'm not sure how to respond to that."

            self.history.append({"role": "assistant", "content": reply})
            return reply

        except Exception as e:
            return f"❌ Error: {e}"

    def clear_history(self):
        self.history = []
        return "🗑️ Conversation history cleared."


# ─────────────────────────────────────────────
# MULTI-CAPABILITY ASSISTANT (Router)
# ─────────────────────────────────────────────

class MultiCapabilityAssistant:
    """
    Routes requests to the right capability:
    - Email Writer (with research)
    - Smart Summarizer (with analytics)
    - Chat Assistant (with memory + tools)
    """

    def __init__(self):
        self.email_writer = EnhancedEmailWriter()
        self.summarizer = SmartSummarizer()
        self.chat_assistant = ChatAssistant()

        print("\n" + "=" * 60)
        print("🤖 Multi-Capability AI Assistant Ready!")
        print("=" * 60)
        print("  ✉️  Email    — 'write email about...'")
        print("  📝  Summarize — 'summarize: [text]'")
        print("  💬  Chat     — anything else!")
        print("  🔧  Tools    — calculator, weather, search, data analysis")
        print("-" * 60)
        print("  Commands: 'help', 'clear', 'quit'")
        print("=" * 60 + "\n")

    def route_request(self, request):
        """Determine which capability handles this request."""
        r = request.lower()
        if any(word in r for word in ['email', 'write to', 'compose', 'draft email']):
            return 'email'
        elif any(word in r for word in ['summarize', 'summary', 'tldr', 'shorten']):
            return 'summarize'
        else:
            return 'chat'

    def process(self, request, **kwargs):
        """Process any request and route it intelligently."""
        if not request.strip():
            return "❌ Please enter something."

        capability = self.route_request(request)

        print(f"\n{'=' * 60}")
        print(f"📥 Request: {request[:80]}{'...' if len(request) > 80 else ''}")
        print(f"🎯 Routing to: {capability.upper()}")
        print("=" * 60)

        if capability == 'email':
            tone = kwargs.get('tone', 'professional')
            result = self.email_writer.write(request, tone=tone)
            print(f"\n{'=' * 60}\n📧 EMAIL\n{'=' * 60}\n{result}\n{'=' * 60}")
            return result

        elif capability == 'summarize':
            # Strip "summarize:" prefix if present
            text = request
            for prefix in ['summarize:', 'summarize ', 'summary:', 'tldr:']:
                if text.lower().startswith(prefix):
                    text = text[len(prefix):].strip()
                    break
            style = kwargs.get('style', 'short')
            result = self.summarizer.summarize(text, style=style)
            print(result)
            return result

        else:
            result = self.chat_assistant.chat(request)
            print(f"\n💬 Response: {result}")
            return result

    def show_help(self):
        print("""
╔══════════════════════════════════════════════════════════╗
║              MULTI-CAPABILITY AI ASSISTANT               ║
╠══════════════════════════════════════════════════════════╣
║  CAPABILITIES                                            ║
║  ✉️  Email Writer                                         ║
║     → 'write email to team about Q3 results'            ║
║     → 'compose email about project delay'               ║
║                                                          ║
║  📝 Smart Summarizer                                     ║
║     → 'summarize: [paste your text here]'               ║
║     → 'tldr: [your text]'                               ║
║                                                          ║
║  💬 Chat Assistant (with memory)                         ║
║     → 'What is machine learning?'                       ║
║     → 'What's the weather in Lahore?'                   ║
║     → 'Calculate 15% of 5000'                           ║
║     → 'Analyze data [85, 90, 78, 92]'                   ║
║                                                          ║
║  COMMANDS                                                ║
║     help   → Show this menu                             ║
║     clear  → Clear chat history                         ║
║     quit   → Exit the assistant                         ║
╚══════════════════════════════════════════════════════════╝
""")


# ─────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────

def main():
    assistant = MultiCapabilityAssistant()

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Goodbye!")
            break

        if not user_input:
            print("Please enter something. Type 'help' for options.\n")
            continue

        if user_input.lower() == 'quit':
            print("\n👋 Goodbye!")
            break
        elif user_input.lower() == 'help':
            assistant.show_help()
        elif user_input.lower() == 'clear':
            print(assistant.chat_assistant.clear_history())
        else:
            assistant.process(user_input)
        print()


if __name__ == "__main__":
    main()
