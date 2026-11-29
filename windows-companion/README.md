# WonderHub JARVIS — Windows Companion

A permission-first Windows 11 desktop companion for WonderHub. This is a separate app; it does not change the existing static website.

## Current starter build

- Desktop control panel built with Python/Tkinter.
- Wake-word activation through Picovoice Porcupine (built-in `jarvis` keyword).
- Keyboard activation: `Ctrl + Alt + J`.
- Speech recognition through the SpeechRecognition Google recognizer (audio is sent to Google's speech service).
- Spoken responses through local `pyttsx3` text-to-speech.
- Allowlisted actions only: open a small set of Windows apps and perform a web search.
- Every action requires a visible approval before it runs.
- Emergency Stop disables voice activation and keyboard activation until re-enabled.

## Requirements

- Windows 11
- Python 3.10 or newer
- A microphone and speakers
- A Picovoice access key for wake-word detection

## Setup

1. Install Python 3.10+ and select **Add Python to PATH**.
2. Open PowerShell in this folder.
3. Create and activate a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your Picovoice access key. Do not commit real keys.
6. Start the app:

   ```powershell
   python app.py
   ```

## Safety model

- JARVIS does not execute arbitrary shell commands or interpret natural language as code.
- Actions are mapped to a fixed allowlist.
- The app asks for confirmation before every action.
- The emergency stop immediately disables both activation paths.
- Microphone audio is processed for wake-word detection locally by Porcupine. When activated, speech recognition currently uses Google's online recognizer; do not use it for confidential speech.
- Do not add administrator privileges, startup persistence, file deletion, or unattended computer control without a separate explicit design and consent.

## Current limitations

This is the first runnable foundation, not the finished JARVIS. ElevenLabs voice integration, local/offline speech recognition, richer app control, and packaging as a Windows installer are later milestones. The wake word requires a valid Picovoice key. The keyboard shortcut works as a fallback when the app is running.

## Project layout

- `app.py` — desktop UI, activation, speech, confirmations and safe actions
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template
- `.gitignore` — excludes secrets and local environments
