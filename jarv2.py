import ollama
import subprocess
import json
import os
from datetime import datetime

# ================= CONFIG =================
MODEL = "qwen2.5:3b"
PIPER_MODEL = "en_US-ryan-medium.onnx"
MEMORY_FILE = "memory.json"

# ================= MEMORY =================
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

def add_memory(entry):
    memory = load_memory()
    memory.append({
        "time": datetime.now().isoformat(),
        "data": entry
    })
    save_memory(memory)

def get_memory_context():
    memory = load_memory()
    recent = memory[-5:]  # last 5 memories
    return "\n".join([m["data"] for m in recent])

# ================= TIME =================
def get_time_info():
    now = datetime.now()
    return now.strftime("Date: %Y-%m-%d, Time: %H:%M:%S")

# ================= SPEAK =================

def speak(text, voice_enabled):
    if not voice_enabled or not text:
        return

    try:
        piper = subprocess.Popen(
            ["piper", "--model", PIPER_MODEL],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )

        audio = piper.communicate(input=text[:300].encode())[0]

        # Speed up playback (1.25x)
        player = subprocess.Popen(
            ["play", "-t", "wav", "-", "tempo", "1.25"],
            stdin=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )
        player.communicate(audio)

    except:
        pass

# ================= LLM =================
def ask_llm(query):
    memory_context = get_memory_context()
    time_info = get_time_info()

    system = f"""
You are JARVIS.

Context about user:
{memory_context}

Current system info:
{time_info}

Rules:
- Be concise and direct
- Be chill, enjoy the nature, speak in a calm, neutral tone
- Use short sentences
- No unnecessary politeness or filler
- No assistant-style phrases (e.g., "I am here to help", "How can I assist", etc.)
- No meta commentary
- Do not explain obvious things
- Answer only what is asked
- Prefer minimal words over complete explanations
- Use memory only if it improves the answer
- If the answer is simple, keep it very short
"""

    response = ollama.generate(
        model=MODEL,
        system=system,
        prompt=query
    )

    return response['response'].strip()

# ================= COMMAND HANDLER =================
def handle_command(user_input):
    lower = user_input.lower()

    # Save memory command
    if lower.startswith("remember "):
        data = user_input[9:]
        add_memory(data)
        return "Noted."

    # Show memory
    if lower == "show memory":
        memory = load_memory()
        if not memory:
            return "Memory is empty."
        return "\n".join([m["data"] for m in memory[-5:]])

    # Time query (instant, no LLM)
    if "time" in lower or "date" in lower:
        return get_time_info()

    return None

# ================= MAIN =================
def main():
    voice_choice = input("Enable voice output? (y/n): ").lower().strip()
    voice_enabled = voice_choice == 'y'

    print("\nJARVIS v2 ready. Type 'exit' to quit.\n")

    while True:
        user_input = input("User: ").strip()

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Exiting...")
            break

        if not user_input:
            continue

        # Check commands first
        cmd_response = handle_command(user_input)

        if cmd_response:
            reply = cmd_response
        else:
            reply = ask_llm(user_input)

        print(f"Jarvis: {reply}")
        speak(reply, voice_enabled)

# ================= RUN =================
if __name__ == "__main__":
    main()
