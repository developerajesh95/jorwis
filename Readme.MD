# TTS Agent — Local Setup (Windows + Python)

A conversational AI agent that speaks aloud using Microsoft Edge neural voices.
Powered by **edge-tts** (free, no API key) + **Claude AI**.

---

## Requirements

- Python 3.9 or higher → https://python.org/downloads
- An Anthropic API key → https://console.anthropic.com

---

## Setup (one time)

Open **Command Prompt** or **PowerShell** in this folder, then run:

```
pip install -r requirements.txt
```

Set your Anthropic API key as an environment variable:

```
# Command Prompt
set ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxx

# PowerShell
$env:ANTHROPIC_API_KEY="sk-ant-xxxxxxxxxx"
```

To make it permanent, add it via:
  Windows Settings → System → Advanced system settings → Environment Variables

---

## Run

```
python tts_agent.py
```

---

## Usage

Just type your message and press Enter. The agent replies in text AND speaks aloud.

| Command | What it does |
|---|---|
| `quit` | Exit the agent |
| `voices` | List all available voices |
| `voice aria` | Switch to Aria voice |
| `voice ryan` | Switch to British male voice |
| `voice sonia` | Switch to British female voice |
| `save` | Keep the last audio file |

---

## Change the agent personality

Open `tts_agent.py` and edit the top section:

```python
AGENT_NAME = "Aria"               # agent's name
AGENT_ROLE = "helpful AI assistant"  # personality/role
VOICE      = "en-US-AriaNeural"   # default voice
SPEED      = "+0%"                # "+10%" faster, "-20%" slower
```

---

## Available voice shortcuts

| Shortcut | Voice |
|---|---|
| aria | en-US-AriaNeural (warm, default) |
| guy | en-US-GuyNeural |
| jenny | en-US-JennyNeural |
| ryan | en-GB-RyanNeural (British) |
| sonia | en-GB-SoniaNeural (British) |
| natasha | en-AU-NatashaNeural (Australian) |

Run `voices` inside the app to see all 400+ available voices.

---

## Audio files

All audio is saved to the `audio_output/` folder as `.mp3` files.
Temporary files are auto-named. Use `save` to keep a permanent copy.