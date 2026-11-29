# WonderHub JARVIS — Windows Companion

A permission-first Windows 11 desktop companion for WonderHub. This is a separate app; it does not change the existing static website.

## Current starter build

- Desktop control panel built with Python/Tkinter.
- Wake-word activation through Picovoice Porcupine. Uses the built-in `jarvis` keyword by default, or a custom Windows `.ppn` model for the exact phrase `Hey JARVIS`.
- Keyboard activation: `Ctrl + Alt + J`.
- Speech recognition through the SpeechRecognition Google recognizer (audio is sent to Google's speech service).
- Spoken responses through ElevenLabs when `ELEVENLABS_API_KEY` is configured; otherwise local `pyttsx3` text-to-speech is used.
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

5. Copy `.env.example` to `.env` and add your Picovoice access key.
6. To use the exact phrase **Hey JARVIS**, open the [Picovoice Console](https://console.picovoice.ai/), create a Porcupine wake word using the phrase `Hey JARVIS`, choose **Windows** as the platform and **English** as the language, then download the `.ppn` model. Save it somewhere on your PC and set `HEY_JARVIS_MODEL_PATH` in `.env` to its full path, for example `C:\\Users\\YourName\\Downloads\\Hey-Jarvis_en_windows.ppn`. Leave this setting blank to use the built-in single-word `Jarvis` keyword.
7. Optionally add your ElevenLabs API key to `.env` to enable natural voice responses. Set `ELEVENLABS_VOICE_ID` to a voice ID from your ElevenLabs account, or keep the example default.
8. Do not commit `.env`, `.ppn` files, or share your API keys.
8. Start the app:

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

This is the first runnable foundation, not the finished JARVIS. ElevenLabs voice output is integrated but requires your own API key and has not yet been tested on your Windows PC. Local/offline speech recognition, richer app control, and packaging as a Windows installer remain later milestones. The wake word requires a valid Picovoice key. The keyboard shortcut works as a fallback when the app is running.

## Project layout

- `app.py` — desktop UI, activation, speech, confirmations and safe actions
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template
- `.gitignore` — excludes secrets and local environments
