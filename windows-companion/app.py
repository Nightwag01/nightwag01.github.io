"""WonderHub JARVIS Windows companion — permission-first starter."""
from __future__ import annotations

import os
import queue
import subprocess
import threading
import urllib.parse
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, scrolledtext

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APPROVED_APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "file explorer": ["explorer.exe"],
    "settings": ["cmd.exe", "/c", "start", "ms-settings:"],
}

AUDIO_SAMPLE_RATE = 16000
AUDIO_FRAME_LENGTH = 1280  # 80 ms, required/preferred by openWakeWord


class JarvisApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("WonderHub JARVIS")
        self.root.geometry("620x560")
        self.root.minsize(540, 480)
        self.root.configure(bg="#10152b")
        self.events: queue.Queue = queue.Queue()
        self.active = False
        self.shutdown = threading.Event()
        self.command_requested = threading.Event()
        self.closing = False
        self.engine_thread: threading.Thread | None = None
        self.hotkey_listener = None

        configured_model = os.getenv("HEY_JARVIS_MODEL_PATH", "").strip()
        self.wake_model_path: Path | None = None
        self.model_config_note = ""
        if configured_model:
            model_path = Path(configured_model).expanduser()
            if not model_path.is_absolute():
                model_path = BASE_DIR / model_path
            if model_path.suffix.lower() == ".tflite":
                self.model_config_note = (
                    "The configured TFLite file is not used by the Windows build; "
                    "JARVIS will use the compatible ONNX model instead."
                )
            else:
                self.wake_model_path = model_path.resolve()
        self.wake_phrase = "Hey JARVIS"
        self.speech_lock = threading.Lock()

        try:
            self.wake_threshold = float(os.getenv("WAKE_WORD_THRESHOLD", "0.5"))
        except ValueError:
            self.wake_threshold = 0.5
        self.wake_threshold = min(max(self.wake_threshold, 0.05), 0.99)

        self._build_ui()
        self.root.after(150, self._poll_events)
        self._start_hotkey()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._log("JARVIS desktop companion ready.")
        self._log("Press Ctrl + Alt + J or enable wake-word listening.")
        self._log("Every computer action will ask for your approval.")
        if self.model_config_note:
            self._log(self.model_config_note)
        if os.getenv("ELEVENLABS_API_KEY", "").strip():
            self._log("Voice output: ElevenLabs Flash v2.5 is configured.")
        else:
            self._log("Voice output: local Windows voice (ElevenLabs key not configured).")

    def _build_ui(self):
        tk.Label(self.root, text="✦ WONDERHUB", bg="#10152b", fg="#8ea7ff",
                 font=("Segoe UI", 11, "bold")).pack(pady=(18, 0))
        tk.Label(self.root, text="JARVIS", bg="#10152b", fg="white",
                 font=("Segoe UI", 28, "bold")).pack()
        self.status = tk.Label(self.root, text="STANDBY", bg="#10152b",
                               fg="#aeb9d6", font=("Segoe UI", 10, "bold"))
        self.status.pack(pady=(0, 12))

        self.transcript = scrolledtext.ScrolledText(
            self.root, height=14, bg="#19213d", fg="#edf1ff",
            insertbackground="white", relief="flat", wrap=tk.WORD,
            font=("Consolas", 10), padx=12, pady=10
        )
        self.transcript.pack(fill=tk.BOTH, expand=True, padx=22, pady=8)
        self.transcript.configure(state=tk.DISABLED)

        controls = tk.Frame(self.root, bg="#10152b")
        controls.pack(fill=tk.X, padx=22, pady=12)
        self.listen_btn = tk.Button(
            controls, text="Enable voice activation", command=self.enable,
            bg="#536dfe", fg="white", activebackground="#7186ff",
            relief="flat", padx=14, pady=10
        )
        self.listen_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        self.stop_btn = tk.Button(
            controls, text="EMERGENCY STOP", command=self.emergency_stop,
            bg="#a8324a", fg="white", activebackground="#c4475d",
            relief="flat", padx=14, pady=10
        )
        self.stop_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(6, 0))

        voice_controls = tk.Frame(self.root, bg="#10152b")
        voice_controls.pack(fill=tk.X, padx=22, pady=(0, 12))
        self.test_voice_btn = tk.Button(
            voice_controls, text="Test voice", command=self.test_voice,
            bg="#26365f", fg="white", activebackground="#354a7d",
            relief="flat", padx=14, pady=9
        )
        self.test_voice_btn.pack(fill=tk.X)

        tk.Label(
            self.root,
            text=f"Wake phrase: “{self.wake_phrase}”  •  Shortcut: Ctrl + Alt + J  •  Approval required",
            bg="#10152b", fg="#9ba8c9", font=("Segoe UI", 9)
        ).pack(pady=(0, 16))

    def _log(self, text: str):
        self.transcript.configure(state=tk.NORMAL)
        self.transcript.insert(tk.END, text + "\n")
        self.transcript.see(tk.END)
        self.transcript.configure(state=tk.DISABLED)

    def _poll_events(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "log":
                    self._log(payload)
                elif kind == "status":
                    self.status.configure(text=payload)
                    if payload == "WAKE WORD UNAVAILABLE":
                        self.listen_btn.configure(text="Enable voice activation")
                elif kind == "command":
                    self._handle_command(payload)
        except queue.Empty:
            pass
        if not self.closing:
            self.root.after(150, self._poll_events)

    def _start_hotkey(self):
        try:
            from pynput import keyboard
            self.hotkey_listener = keyboard.GlobalHotKeys({
                "<ctrl>+<alt>+j": self._hotkey_trigger
            })
            self.hotkey_listener.start()
        except Exception as exc:
            self._log(f"Keyboard shortcut unavailable: {exc}")

    def _hotkey_trigger(self):
        if self.active:
            self.events.put(("log", "Shortcut activated. Listening for one command…"))
            self.command_requested.set()
        else:
            self.events.put(("log", "Voice activation is stopped. Enable it first."))

    def enable(self):
        if self.active:
            self._log("Voice activation is already enabled.")
            return
        if self.wake_model_path and not self.wake_model_path.is_file():
            messagebox.showerror(
                "Custom ONNX model not found",
                "The HEY_JARVIS_MODEL_PATH in .env must point to an existing "
                "ONNX (.onnx) wake-word model. Remove that setting to use the "
                "built-in Hey JARVIS model."
            )
            return

        self.active = True
        self.shutdown.clear()
        self.command_requested.clear()
        self.status.configure(text=f"LOADING “{self.wake_phrase.upper()}”")
        self.listen_btn.configure(text="Voice activation enabled")
        self._log("Loading the Hey JARVIS wake-word model (first run may download it).")
        self.engine_thread = threading.Thread(target=self._wake_word_loop, daemon=True)
        self.engine_thread.start()

    def emergency_stop(self):
        self.active = False
        self.shutdown.set()
        self.command_requested.clear()
        self.status.configure(text="EMERGENCY STOP — STANDBY")
        self.listen_btn.configure(text="Enable voice activation")
        self._log("EMERGENCY STOP engaged. Microphone wake-word loop disabled.")
        self._speak_async("Emergency stop enabled. Voice activation is off.")

    def _wake_word_loop(self):
        audio = None
        stream = None
        try:
            import numpy as np
            import pyaudio
            import requests
            import openwakeword
            from openwakeword.model import Model

            # Windows uses ONNX Runtime rather than the LiteRT/TFLite runtime.
            # Download only the ONNX model files. This also handles upgrades
            # where older TFLite files already exist in openWakeWord's folder.
            model_dir = Path(openwakeword.__file__).resolve().parent / "resources" / "models"
            model_dir.mkdir(parents=True, exist_ok=True)
            model_sources = list(openwakeword.FEATURE_MODELS.values())
            if not self.wake_model_path:
                model_sources.append(openwakeword.MODELS["hey_jarvis"])
            for model_info in model_sources:
                model_url = model_info["download_url"].replace(".tflite", ".onnx")
                target_path = model_dir / Path(model_url).name
                if not target_path.is_file():
                    response = requests.get(model_url, timeout=(10, 60))
                    response.raise_for_status()
                    temporary_path = target_path.with_name(target_path.name + ".download")
                    temporary_path.write_bytes(response.content)
                    temporary_path.replace(target_path)

            model_path = self.wake_model_path or (model_dir / "hey_jarvis_v0.1.onnx")
            if not model_path.is_file():
                raise FileNotFoundError(
                    f"ONNX wake-word model not found: {model_path}. "
                    "Check the internet connection or HEY_JARVIS_MODEL_PATH."
                )
            self.events.put(("log", f"Using ONNX wake-word model: {model_path}"))
            wake_model = Model(
                wakeword_models=[str(model_path)],
                inference_framework="onnx",
            )
            audio = pyaudio.PyAudio()

            def open_microphone():
                return audio.open(
                    rate=AUDIO_SAMPLE_RATE,
                    channels=1,
                    format=pyaudio.paInt16,
                    input=True,
                    frames_per_buffer=AUDIO_FRAME_LENGTH,
                )

            stream = open_microphone()
            self.events.put(("status", f"LISTENING FOR “{self.wake_phrase.upper()}”"))
            self.events.put(("log", f"Ready. Say “{self.wake_phrase}” to activate."))

            while self.active and not self.shutdown.is_set():
                if self.command_requested.is_set():
                    self.command_requested.clear()
                    if stream:
                        stream.stop_stream()
                        stream.close()
                        stream = None
                    self.events.put(("status", "LISTENING TO COMMAND"))
                    self._capture_command()
                    wake_model.reset()
                    if self.active and not self.shutdown.is_set():
                        stream = open_microphone()
                        self.events.put(("status", f"LISTENING FOR “{self.wake_phrase.upper()}”"))
                    continue

                pcm = stream.read(AUDIO_FRAME_LENGTH, exception_on_overflow=False)
                frame = np.frombuffer(pcm, dtype=np.int16)
                scores = wake_model.predict(frame)
                score = max((float(value) for value in scores.values()), default=0.0)
                if score >= self.wake_threshold:
                    self.events.put(("log", f"Wake phrase detected (score {score:.2f})."))
                    self.command_requested.set()

        except Exception as exc:
            self.events.put(("log", f"Wake-word listener error: {exc}"))
            self.events.put(("status", "WAKE WORD UNAVAILABLE"))
            self.active = False
            self.events.put(("log", "Check openWakeWord/ONNX Runtime installation, model download and microphone access."))
        finally:
            if stream:
                try:
                    stream.stop_stream()
                    stream.close()
                except Exception:
                    pass
            if audio:
                audio.terminate()

    def _capture_command(self):
        if not self.active:
            return
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            with sr.Microphone(sample_rate=AUDIO_SAMPLE_RATE) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.35)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
            if not self.active:
                return
            command = recognizer.recognize_google(audio).strip()
            self.events.put(("log", f"You: {command}"))
            self.events.put(("command", command))
        except Exception as exc:
            self.events.put(("log", f"Could not understand audio: {exc}"))

    def _handle_command(self, phrase: str):
        normalized = phrase.lower().strip()
        if normalized in {"stop listening", "emergency stop", "cancel jarvis"}:
            self.emergency_stop()
            return

        action = None
        for app_name in APPROVED_APPS:
            if normalized in {f"open {app_name}", app_name}:
                action = ("app", app_name)
                break

        if normalized.startswith("search the web for "):
            query = phrase[len("search the web for "):].strip()
            if query:
                action = ("search", query)

        if not action:
            self._log("JARVIS: I can open Notepad, Calculator, File Explorer or Settings, or search the web. No action taken.")
            self._speak_async("I don't have an approved action for that request. No changes were made.")
            return

        description = (
            f"Open {action[1]}?"
            if action[0] == "app"
            else f"Search the web for:\n\n{action[1]}?"
        )
        if messagebox.askyesno("JARVIS permission request", description):
            try:
                if action[0] == "app":
                    subprocess.Popen(APPROVED_APPS[action[1]], shell=False)
                    result = f"Opened {action[1]}."
                else:
                    url = "https://www.google.com/search?q=" + urllib.parse.quote(action[1])
                    webbrowser.open(url)
                    result = "Opened your web search."
                self._log("JARVIS: " + result)
                self._speak_async(result)
            except Exception as exc:
                self._log(f"Action failed: {exc}")
        else:
            self._log("Permission declined. Nothing was changed.")
            self._speak_async("Understood. I did not take that action.")

    def test_voice(self):
        """Play a short sample without triggering any computer action."""
        if os.getenv("ELEVENLABS_API_KEY", "").strip():
            self._log("JARVIS: Testing ElevenLabs voice output.")
        else:
            self._log("JARVIS: Testing the local Windows voice.")
        self._speak_async("Hello. I am JARVIS. My voice system is ready.")

    def _speak_async(self, text: str):
        """Speak through ElevenLabs Flash when configured; otherwise use local TTS."""
        def speak():
            with self.speech_lock:
                api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
                if api_key:
                    audio_path = None
                    try:
                        import requests
                        import winsound
                        import tempfile
                        import wave

                        voice_id = os.getenv(
                            "ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb"
                        ).strip() or "JBFqnCBsd6RMkjVDRZzb"
                        model_id = os.getenv(
                            "ELEVENLABS_MODEL_ID", "eleven_flash_v2_5"
                        ).strip() or "eleven_flash_v2_5"
                        response = requests.post(
                            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                            params={"output_format": "pcm_24000"},
                            headers={
                                "xi-api-key": api_key,
                                "Content-Type": "application/json",
                                "Accept": "audio/pcm",
                            },
                            json={"text": text, "model_id": model_id},
                            timeout=(10, 45),
                        )
                        response.raise_for_status()
                        pcm_audio = response.content
                        if not pcm_audio or len(pcm_audio) % 2:
                            raise ValueError("ElevenLabs returned invalid PCM audio.")

                        with tempfile.NamedTemporaryFile(
                            suffix=".wav", delete=False
                        ) as audio_file:
                            audio_path = audio_file.name
                        with wave.open(audio_path, "wb") as wav_file:
                            wav_file.setnchannels(1)
                            wav_file.setsampwidth(2)
                            wav_file.setframerate(24000)
                            wav_file.writeframes(pcm_audio)
                        winsound.PlaySound(audio_path, winsound.SND_FILENAME)
                        return
                    except Exception as exc:
                        self.events.put((
                            "log",
                            f"ElevenLabs speech failed; using local voice instead: {exc}"
                        ))
                    finally:
                        if audio_path:
                            try:
                                os.unlink(audio_path)
                            except OSError:
                                pass

                try:
                    import pyttsx3
                    engine = pyttsx3.init()
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                except Exception as exc:
                    self.events.put(("log", f"Speech output unavailable: {exc}"))

        threading.Thread(target=speak, daemon=True).start()

    def close(self):
        self.closing = True
        self.active = False
        self.shutdown.set()
        self.command_requested.clear()
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    JarvisApp(root)
    root.mainloop()
