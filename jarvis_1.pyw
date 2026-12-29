"""Jarvis.1: web screen + settings + wake word + desktop modes."""
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

if sys.stdout is None:  # no black window, so give printing somewhere to go
    sys.stdout = sys.stderr = open(os.devnull, "w")

import jarvis_web as web

if len(sys.argv) == 4 and sys.argv[1] == "--say":
    web.work.speak(int(sys.argv[2]), sys.argv[3])
    sys.exit()

import jarvis_modes as modes
import webview

hud, winreg = web.hud, modes.winreg
CONFIG = Path.home() / "jarvis_1.json"
PORT = 51717  # used so only one Jarvis runs at a time
DEFAULTS = {"name": "", "model": "", "key": "", "wake": True, "startup": True}
modes.ALWAYS.append("jarvis1")


def load():
    try:
        return {**DEFAULTS, **json.loads(CONFIG.read_text())}
    except (OSError, ValueError):
        return dict(DEFAULTS)


def use(config):
    hud.MODEL = config["model"] or hud.MODEL
    hud.API_KEY = config["key"] or hud.API_KEY
    if not winreg:
        return
    command = f'"{Path(sys.executable).with_name("pythonw.exe")}" "{Path(__file__).resolve()}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, modes.RUN, 0, winreg.KEY_SET_VALUE) as key:
        if config["startup"]:
            winreg.SetValueEx(key, "Jarvis1", 0, winreg.REG_SZ, command)
        # Jarvis 00 is built in now, so it doesn't need to start by itself
        for old in ["Jarvis00"] + ([] if config["startup"] else ["Jarvis1"]):
            try:
                winreg.DeleteValue(key, old)
            except FileNotFoundError:
                pass


def show_window():
    web.window.show()
    web.window.restore()


class Brain(web.Brain):
    quitting = False

    def handle(self, text):
        command = text.lower().strip().rstrip(".?!").removeprefix("jarvis ")
        mode = command.removesuffix(" mode").title()
        if command.endswith(" mode") and mode in modes.MODES:
            self.show("You", text)
            try:
                problems, missing = modes.apply(mode)
                notes = [f"{mode} mode is on."]
                if problems:
                    notes.append("Couldn't move: " + ", ".join(problems))
                if missing:
                    notes.append("Couldn't find: " + ", ".join(missing))
                self.say(" ".join(notes))
            except OSError as error:
                self.say(f"I couldn't change the desktop: {error}")
        elif command == "restore desktop":
            self.show("You", text)
            problems = modes.restore()
            self.say("Couldn't restore: " + ", ".join(problems) if problems else "Desktop restored")
        else:
            super().handle(text)

    def wake_loop(self, config):
        """Waits for the word Jarvis. This runs offline: no audio leaves the PC."""
        try:
            import sounddevice as sd
            from vosk import KaldiRecognizer, Model, SetLogLevel

            SetLogLevel(-1)
            model = Model(lang="en-us")  # downloads once, about 40 MB
            while not self.quitting:
                if not config["wake"] or self.hands_free or self.state() != "STANDBY":
                    time.sleep(0.3)
                    continue
                ear = KaldiRecognizer(model, 16000, '["jarvis", "hey jarvis", "[unk]"]')
                with sd.RawInputStream(samplerate=16000, blocksize=4000, channels=1, dtype="int16") as mic:
                    while config["wake"] and self.state() == "STANDBY" and not self.hands_free:
                        if ear.AcceptWaveform(bytes(mic.read(4000)[0])) and "jarvis" in ear.Result():
                            show_window()
                            self.say("Yes?")
                            while self.state() == "SPEAKING":
                                time.sleep(0.1)
                            self.talk()
                            break
        except Exception as error:
            self.show("Jarvis", f"The wake word isn't working: {error}")


class Api(web.Api):
    def __init__(self, brain, config):
        super().__init__(brain)
        self._config = config

    def settings(self):
        return {**self._config, "key": "", "has_key": bool(hud.API_KEY), "model": hud.MODEL}

    def save(self, new):
        for item in DEFAULTS:
            if item in new and (item != "key" or new[item]):
                self._config[item] = new[item]
        CONFIG.write_text(json.dumps(self._config))
        use(self._config)

    def quit(self):
        self._brain.quitting = True
        web.window.destroy()


def main():
    try:
        server = socket.create_server(("127.0.0.1", PORT))
    except OSError:  # already running: just show that one
        socket.create_connection(("127.0.0.1", PORT), 2).close()
        return
    config = load()
    use(config)
    brain = Brain()
    if config["name"]:
        brain.history = [{"role": "user", "parts": [{"text": f"My name is {config['name']}."}]},
                         {"role": "model", "parts": [{"text": "Got it."}]}]
    page = Path(__file__).with_name("jarvis_1.html")
    web.window = webview.create_window("Jarvis.1", str(page), js_api=Api(brain, config), width=1200,
                                       height=760, min_size=(900, 600), background_color="#0b1014")

    def closing():  # the X hides Jarvis so he can still hear his name
        if brain.quitting or not config["wake"]:
            brain.quitting = True
            return True
        threading.Timer(0.1, web.window.hide).start()
        return False

    def reopen():
        while True:
            server.accept()[0].close()
            show_window()

    web.window.events.closing += closing
    for job, args in ((brain.loop, ()), (brain.wake_loop, (config,)), (reopen, ())):
        threading.Thread(target=job, args=args, daemon=True).start()
    brain.say(f"Jarvis point one ready. {config['name']}")
    webview.start(private_mode=False)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, str(error), "Jarvis.1 error", 16)
