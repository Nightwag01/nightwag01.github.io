# WonderHub JARVIS — Windows Companion

A permission-first Windows 11 desktop companion for WonderHub. This is a separate app; it does not change the existing static website.

## Current starter build

- Desktop control panel built with Python/Tkinter.
- Local **openWakeWord** detection for the full phrase **Hey JARVIS**.
- Uses the official ONNX wake-word model on Windows; the app downloads it and the shared audio-feature models automatically on first activation.
- Keyboard activation: `Ctrl + Alt + J`.
- Speech recognition through the SpeechRecognition Google recognizer (command audio is sent to Google's speech service).
- Spoken responses through **ElevenLabs Flash v2.5** when configured; otherwise local `pyttsx3` text-to-speech is used.
- A **Test voice** button lets you check speech output without running a computer action.
- Allowlisted actions only: open a small set of Windows apps and perform a web search.
- Every computer action requires visible approval before it runs.
- Emergency Stop disables voice activation; the keyboard shortcut cannot reactivate it until voice activation is enabled again.

## Requirements

- Windows 11, 64-bit Windows
- Python 3.11 or newer recommended
- A microphone and speakers
- Internet connection for first-time wake-word model download, Google speech recognition and optional ElevenLabs speech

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

5. Copy `.env.example` to `.env`. By default, JARVIS downloads the official Hey JARVIS ONNX model automatically; you do not need to move the `.tflite` file you downloaded into the project. If you have a different custom ONNX model, set `HEY_JARVIS_MODEL_PATH` to its full path.
6. To enable ElevenLabs, add your API key to `.env`. Keep the example voice ID or replace it with a voice ID from your ElevenLabs account. The default speech model is `eleven_flash_v2_5`.
7. Start the app:

   ```powershell
   python app.py
   ```

On first wake-word activation, openWakeWord downloads its shared audio-feature files and the Hey JARVIS ONNX model into its installed package's model folder. An internet connection is required for this one-time setup. Wake-word inference then runs locally on your PC. The downloaded model files are not committed to Git.

## Safety and privacy

- JARVIS does not execute arbitrary shell commands or interpret natural language as code.
- Actions are mapped to a fixed allowlist.
- The app asks for confirmation before every computer action.
- Emergency Stop disables the microphone listener and voice activation.
- Wake-word detection runs locally.
- When activated, speech recognition currently uses Google's online recognizer; command audio is sent to Google. Do not use it for confidential speech.
- If an ElevenLabs API key is configured, the response text is sent to ElevenLabs to generate speech. Without a key, speech stays on the PC through `pyttsx3`.
- API keys belong only in your local `.env` file. Never commit `.env` or share your keys.
- Do not add administrator privileges, startup persistence, file deletion, or unattended computer control without a separate explicit design and consent.

## Model license

The upstream openWakeWord pre-trained models are distributed under **CC BY-NC-SA 4.0**. That permits personal/non-commercial use subject to the license terms; do not use this model commercially unless you obtain the appropriate permission or license.

## Current limitations

This is the first runnable foundation, not the finished JARVIS. The code has not yet been tested on your Windows PC. Microphone detection, ONNX model download, ElevenLabs playback and local TTS still need a real Windows test. Speech recognition is online. Local/offline speech recognition, richer app control, and packaging as a Windows installer remain later milestones.

## Project layout

- `app.py` — desktop UI, activation, speech, confirmations and safe actions
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template
- `.env` — your local API key and optional settings (never committed)
- `.gitignore` — excludes secrets and local environments
