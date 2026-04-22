"""
TTS Agent — powered by edge-tts + Claude AI
Run: python tts_agent.py
"""

import asyncio
import os
import sys
import json
import subprocess
import tempfile
from datetime import datetime
import anthropic
import edge_tts

# ── Configuration ─────────────────────────────────────────────────────────────

AGENT_NAME = "Aria"
AGENT_ROLE = "helpful AI assistant"
VOICE      = "en-US-AriaNeural"   # change this to any voice (see list_voices())
SPEED      = "+0%"                 # e.g. "+10%" faster, "-10%" slower
OUTPUT_DIR = "audio_output"

# ── Available voices (a few favourites) ───────────────────────────────────────
VOICE_OPTIONS = {
    "aria"    : "en-US-AriaNeural",       # warm, conversational (default)
    "guy"     : "en-US-GuyNeural",        # clear male voice
    "jenny"   : "en-US-JennyNeural",      # friendly female
    "ryan"    : "en-GB-RyanNeural",       # British male
    "sonia"   : "en-GB-SoniaNeural",      # British female
    "natasha" : "en-AU-NatashaNeural",    # Australian female
}

# ── Anthropic client ───────────────────────────────────────────────────────────
client = anthropic.Anthropic()           # reads ANTHROPIC_API_KEY from env

# ── Helpers ───────────────────────────────────────────────────────────────────

def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def play_audio(path: str):
    """Play an audio file cross-platform."""
    if sys.platform.startswith("win"):
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.run(["afplay", path])
    else:
        subprocess.run(["ffplay", "-nodisp", "-autoexit", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def text_to_speech(text: str, filename: str | None = None, voice: str = VOICE) -> str:
    """Convert text to speech using edge-tts and save to file."""
    ensure_output_dir()
    if filename is None:
        filename = f"tts_{timestamp()}.mp3"
    filepath = os.path.join(OUTPUT_DIR, filename)

    communicate = edge_tts.Communicate(text, voice, rate=SPEED)
    await communicate.save(filepath)
    return filepath


def ask_claude(user_message: str, conversation_history: list) -> str:
    """Send a message to Claude and get a response optimised for speech."""
    system_prompt = f"""You are {AGENT_NAME}, a {AGENT_ROLE}.

IMPORTANT — your replies will be read aloud by a text-to-speech engine, so:
- Write naturally spoken sentences only. No markdown, no bullet points, no headers.
- Spell out numbers and abbreviations (e.g. "three hundred" not "300", "et cetera" not "etc.").
- Keep responses concise — 2 to 4 sentences unless the user asks for more detail.
- Use natural pauses via commas and ellipses where helpful.
- Never use special characters like asterisks, hashtags, or brackets."""

    messages = conversation_history + [{"role": "user", "content": user_message}]

    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=512,
        system=system_prompt,
        messages=messages,
    )
    return response.content[0].text


async def list_voices():
    """Print all available edge-tts voices."""
    voices = await edge_tts.list_voices()
    print(f"\n{'NAME':<30} {'LOCALE':<12} {'GENDER'}")
    print("-" * 55)
    for v in voices:
        print(f"{v['ShortName']:<30} {v['Locale']:<12} {v['Gender']}")
    print()


# ── Main conversation loop ────────────────────────────────────────────────────

async def main():
    ensure_output_dir()
    conversation_history = []

    print("=" * 55)
    print(f"  TTS Agent — {AGENT_NAME}")
    print(f"  Voice : {VOICE}")
    print(f"  Output: {OUTPUT_DIR}/")
    print("=" * 55)
    print("Commands:  'quit' exit  |  'voice <name>' switch voice")
    print("           'voices' list all  |  'save' keep last audio")
    print("-" * 55)

    current_voice = VOICE
    last_audio_path = None

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        # ── Special commands ──────────────────────────────────────────────────
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Goodbye!")
            break

        if user_input.lower() == "voices":
            await list_voices()
            continue

        if user_input.lower().startswith("voice "):
            key = user_input[6:].strip().lower()
            if key in VOICE_OPTIONS:
                current_voice = VOICE_OPTIONS[key]
                print(f"[Voice switched to: {current_voice}]")
            else:
                current_voice = key          # allow raw voice name
                print(f"[Voice set to: {current_voice}]")
            continue

        if user_input.lower() == "save" and last_audio_path:
            saved = last_audio_path.replace("_tmp", "")
            os.rename(last_audio_path, saved)
            print(f"[Saved as: {saved}]")
            continue

        # ── Normal turn ───────────────────────────────────────────────────────
        print(f"\n{AGENT_NAME}: ", end="", flush=True)

        # 1. Get Claude response
        reply = ask_claude(user_input, conversation_history)
        print(reply)

        # 2. Update conversation history (keep last 10 turns to save tokens)
        conversation_history.append({"role": "user", "content": user_input})
        conversation_history.append({"role": "assistant", "content": reply})
        if len(conversation_history) > 20:
            conversation_history = conversation_history[-20:]

        # 3. Convert reply to speech
        audio_path = await text_to_speech(reply, f"tts_tmp_{timestamp()}.mp3", voice=current_voice)
        last_audio_path = audio_path
        print(f"[Audio: {audio_path}]")

        # 4. Play the audio
        play_audio(audio_path)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    asyncio.run(main())