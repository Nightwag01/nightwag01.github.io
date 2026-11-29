# WonderHub JARVIS — Windows Companion

A permission-first Windows 11 desktop companion for WonderHub. This is a separate app; it does not change the existing static website.

## Current starter build

- Desktop control panel built with Python/Tkinter.
- Local **openWakeWord** detection for the phrase **Hey JARVIS**, using your `hey_jarvis_v0.1.tflite` model and LiteRT.
- Keyboard activation: `Ctrl + Alt + J`.
- Speech recognition through the SpeechRecognition Google recognizer (audio is sent to Google's speech service).
- Spoken responses through ElevenLabs when `ELEVENLABS_API_KEY` is configured; otherwise local `pyttsx3` text-to-speech is used.
- Allowlisted actions only: open a small set of Windows apps and perform a web search.
- Every computer action requires visible approval before it runs.
- Emergency Stop disables voice activation; the keyboard shortcut cannot reactivate it until voice activation is enabled again.

## Requirements

- Windows 11, 64-bit Windows
- Python 3.11 or newer recommended
- A microphone and speakers
- The `hey_jarvis_v0.1.tflite` model file

## Setup

1. Install Python 3.11+ and select **Add Python to PATH**.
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

5. Create a `models` folder inside `windows-companion` and copy your downloaded `hey_jarvis_v0.1.tflite` file into it. The expected path is `windows-companion/models/hey_jarvis_v0.1.tflite`. Alternatively, copy `.env.example` to `.env` and set `HEY_JARVIS_MODEL_PATH` to the model's full path.
6. Optionally add your ElevenLabs API key to `.env` to enable natural voice responses. Set `ELEVENLABS_VOICE_ID` to a voice ID from your ElevenLabs account, or keep the example default.
7. Start the app:

   ```powershell
   python app.py
   ```

On first wake-word startup, openWakeWord downloads its shared audio-feature models. An internet connection is required for this one-time setup. Wake-word inference then runs locally on your PC. Keep the downloaded `.tflite` model local; it is excluded from Git.

## Safety and privacy

- JARVIS does not execute arbitrary shell commands or interpret natural language as code.
- Actions are mapped to a fixed allowlist.
- The app asks for confirmation before every computer action.
- Emergency Stop disables the microphone listener and voice activation.
- Wake-word detection runs locally. When activated, speech recognition currently uses Google's online recognizer; command audio is sent to Google. Do not use it for confidential speech.
- API keys belong only in your local `.env` file. Never commit `.env` or share your keys.
- Do not add administrator privileges, startup persistence, file deletion, or unattended computer control without a separate explicit design and consent.

## Model license

The upstream openWakeWord pre-trained models are distributed under **CC BY-NC-SA 4.0**. That permits personal/non-commercial use subject to the license terms; do not use this model commercially unless you obtain the appropriate permission or license.

## Current limitations

This is the first runnable foundation, not the finished JARVIS. The code is updated for the openWakeWord + LiteRT path, but microphone detection, model compatibility and speech playback have **not yet been tested on your Windows PC**. ElevenLabs voice output still requires your own API key. Local/offline speech recognition, richer app control, and packaging as a Windows installer remain later milestones.

## Project layout

- `app.py` — desktop UI, activation, speech, confirmations and safe actions
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template
- `models/` — local wake-word model (not committed)
- `.gitignore` — excludes secrets and local environments
