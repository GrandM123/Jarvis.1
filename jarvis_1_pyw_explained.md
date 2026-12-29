# jarvis_1.pyw, line by line

## What this file does

This is Jarvis.1, the newest version. It opens the web-style screen and adds settings, Windows startup, the "Jarvis" wake word and the Study, Play and Music desktop modes. It reuses jarvis_web.py and jarvis_modes.py, and shows jarvis_1.html.

## Each line

Blank lines are left out. They only space the code.

**Line 1:** `"""Jarvis.1: web screen + settings + wake word + desktop modes."""`  
A description of the whole program, kept inside the file for readers.

**Line 2:** `import json`  
Loads the tool for reading and writing JSON, the format used to save settings and lists.

**Line 3:** `import os`  
Loads tools for talking to the operating system.

**Line 4:** `import socket`  
Loads networking tools, used here to stop two copies running at once.

**Line 5:** `import sys`  
Loads information about the running Python program, such as its command-line words.

**Line 6:** `import threading`  
Loads threads, which let several jobs run at the same time.

**Line 7:** `import time`  
Loads time tools, used for short pauses.

**Line 8:** `from pathlib import Path`  
Loads Path, a neat way of working with file and folder locations.

**Line 10:** `if sys.stdout is None:  # no black window, so give printing somewhere to go`  
Checks whether there is nowhere to print, which happens with a .pyw file.

**Line 11:** `sys.stdout = sys.stderr = open(os.devnull, "w")`  
Sends printed text and errors to a "nothing" file so that printing can't crash the program.

**Line 13:** `import jarvis_web as web`  
Loads jarvis_web.py under the short name web. It holds the brain and web screen code.

**Line 15:** `if len(sys.argv) == 4 and sys.argv[1] == "--say":`  
Checks whether this copy was started only to speak a sentence.

**Line 16:** `web.work.speak(int(sys.argv[2]), sys.argv[3])`  
Speaks the sentence using the chosen voice number.

**Line 17:** `sys.exit()`  
Closes that speaking copy when it has finished.

**Line 19:** `import jarvis_modes as modes`  
Loads jarvis_modes.py, the desktop sorting code from Jarvis 00.

**Line 20:** `import webview`  
Loads pywebview, which shows a web page inside an app window.

**Line 22:** `hud, winreg = web.hud, modes.winreg`  
Gives short names to the AI settings file and to the Windows registry tool.

**Line 23:** `CONFIG = Path.home() / "jarvis_1.json"`  
Sets where the settings are saved: jarvis_1.json in your user folder.

**Line 24:** `PORT = 51717  # used so only one Jarvis runs at a time`  
Picks a port number on your own PC, used to detect a copy that is already open.

**Line 25:** `DEFAULTS = {"name": "", "model": "", "key": "", "wake": True, "startup": True}`  
The settings used before you change anything: empty name, model and key, with wake word and startup on.

**Line 26:** `modes.ALWAYS.append("jarvis1")`  
Adds "jarvis1" to the desktop items that the modes never move.

**Line 29:** `def load():`  
Starts the function that reads your saved settings.

**Line 30:** `try:`  
Begins an attempt that might fail.

**Line 31:** `return {**DEFAULTS, **json.loads(CONFIG.read_text())}`  
Reads the settings file and lays your saved values over the defaults.

**Line 32:** `except (OSError, ValueError):`  
Catches the case where the file is missing or damaged.

**Line 33:** `return dict(DEFAULTS)`  
Returns the plain defaults instead.

**Line 36:** `def use(config):`  
Starts the function that applies the settings.

**Line 37:** `hud.MODEL = config["model"] or hud.MODEL`  
Uses your saved AI model, or keeps the current one if you left it empty.

**Line 38:** `hud.API_KEY = config["key"] or hud.API_KEY`  
Uses your saved API key, or keeps the current one if you left it empty.

**Line 39:** `if not winreg:`  
Checks whether the Windows registry is unavailable.

**Line 40:** `return`  
Stops here if so, because startup can't be set.

**Line 41:** `command = f'"{Path(sys.executable).with_name("pythonw.exe")}" "{Path(__file__).resolve()}"'`  
Builds the command Windows will run at sign-in: pythonw followed by this file.

**Line 42:** `with winreg.OpenKey(winreg.HKEY_CURRENT_USER, modes.RUN, 0, winreg.KEY_SET_VALUE) as key:`  
Opens the registry list of programs that start with Windows, so it can be changed.

**Line 43:** `if config["startup"]:`  
Checks whether you want Jarvis to start with Windows.

**Line 44:** `winreg.SetValueEx(key, "Jarvis1", 0, winreg.REG_SZ, command)`  
Adds Jarvis.1 to the startup list.

**Line 45:** `# Jarvis 00 is built in now, so it doesn't need to start by itself`  
A note explaining why the old Jarvis 00 startup entry gets removed.

**Line 46:** `for old in ["Jarvis00"] + ([] if config["startup"] else ["Jarvis1"]):`  
Goes through the entries to remove: always Jarvis00, plus Jarvis1 if startup is off.

**Line 47:** `try:`  
Begins an attempt that might fail.

**Line 48:** `winreg.DeleteValue(key, old)`  
Removes that startup entry.

**Line 49:** `except FileNotFoundError:`  
Catches the case where the entry was never there.

**Line 50:** `pass`  
Does nothing in that case.

**Line 53:** `def show_window():`  
Starts the function that brings the window back.

**Line 54:** `web.window.show()`  
Shows a hidden window.

**Line 55:** `web.window.restore()`  
Un-minimizes it.

**Line 58:** `class Brain(web.Brain):`  
Makes a new Brain that keeps everything the web brain can do and adds more.

**Line 59:** `quitting = False`  
A flag that becomes True when Jarvis is really closing.

**Line 61:** `def handle(self, text):`  
Starts the function that handles each command you type or say.

**Line 62:** `command = text.lower().strip().rstrip(".?!").removeprefix("jarvis ")`  
Tidies the text: lowercase, no outer spaces or end punctuation, and no leading "jarvis".

**Line 63:** `mode = command.removesuffix(" mode").title()`  
Takes the word "mode" off the end and capitalizes what's left, giving Study, Play or Music.

**Line 64:** `if command.endswith(" mode") and mode in modes.MODES:`  
Checks whether you asked for one of those desktop modes.

**Line 65:** `self.show("You", text)`  
Shows your command in the chat.

**Line 66:** `try:`  
Begins an attempt that might fail.

**Line 67:** `problems, missing = modes.apply(mode)`  
Rearranges the desktop and collects anything it couldn't move or find.

**Line 68:** `notes = [f"{mode} mode is on."]`  
Starts the reply sentence.

**Line 69:** `if problems:`  
Checks whether anything couldn't be moved.

**Line 70:** `notes.append("Couldn't move: " + ", ".join(problems))`  
Adds those names to the reply.

**Line 71:** `if missing:`  
Checks whether any app couldn't be found.

**Line 72:** `notes.append("Couldn't find: " + ", ".join(missing))`  
Adds those names to the reply.

**Line 73:** `self.say(" ".join(notes))`  
Joins the parts and says them.

**Line 74:** `except OSError as error:`  
Catches file errors while changing the desktop.

**Line 75:** `self.say(f"I couldn't change the desktop: {error}")`  
Tells you what went wrong.

**Line 76:** `elif command == "restore desktop":`  
Otherwise, checks for the command "restore desktop".

**Line 77:** `self.show("You", text)`  
Shows your command in the chat.

**Line 78:** `problems = modes.restore()`  
Moves the stored items back and lists any failures.

**Line 79:** `self.say("Couldn't restore: " + ", ".join(problems) if problems else "Desktop restored")`  
Says which items failed, or that the desktop was restored.

**Line 80:** `else:`  
For every other command:

**Line 81:** `super().handle(text)`  
Passes it to the normal web brain.

**Line 83:** `def wake_loop(self, config):`  
Starts the function that listens for the wake word.

**Line 84:** `"""Waits for the word Jarvis. This runs offline: no audio leaves the PC."""`  
Explains that this listening works offline.

**Line 85:** `try:`  
Begins an attempt, so any error can be reported.

**Line 86:** `import sounddevice as sd`  
Loads the library that records from the microphone.

**Line 87:** `from vosk import KaldiRecognizer, Model, SetLogLevel`  
Loads Vosk, the offline speech recognizer.

**Line 89:** `SetLogLevel(-1)`  
Turns off Vosk's technical messages.

**Line 90:** `model = Model(lang="en-us")  # downloads once, about 40 MB`  
Loads the English speech model, downloading it the first time.

**Line 91:** `while not self.quitting:`  
Keeps looping until Jarvis is closing.

**Line 92:** `if not config["wake"] or self.hands_free or self.state() != "STANDBY":`  
Checks whether wake listening should pause: switched off, hands-free on, or Jarvis busy.

**Line 93:** `time.sleep(0.3)`  
Waits a moment.

**Line 94:** `continue`  
Goes back to the top of the loop.

**Line 95:** `ear = KaldiRecognizer(model, 16000, '["jarvis", "hey jarvis", "[unk]"]')`  
Creates a recognizer that only listens for "jarvis", "hey jarvis" or unknown sounds.

**Line 96:** `with sd.RawInputStream(samplerate=16000, blocksize=4000, channels=1, dtype="int16") as mic:`  
Opens the microphone, reading sound in quarter-second pieces.

**Line 97:** `while config["wake"] and self.state() == "STANDBY" and not self.hands_free:`  
Keeps listening while the wake word is on and Jarvis is idle.

**Line 98:** `if ear.AcceptWaveform(bytes(mic.read(4000)[0])) and "jarvis" in ear.Result():`  
Feeds in a piece of sound and checks whether a finished phrase contains "jarvis".

**Line 99:** `show_window()`  
Brings the window up.

**Line 100:** `self.say("Yes?")`  
Says "Yes?".

**Line 101:** `while self.state() == "SPEAKING":`  
Waits while Jarvis is still speaking, so he doesn't hear himself.

**Line 102:** `time.sleep(0.1)`  
Pauses briefly between checks.

**Line 103:** `self.talk()`  
Starts listening for your command.

**Line 104:** `break`  
Leaves the wake loop so the microphone is freed.

**Line 105:** `except Exception as error:`  
Catches any problem, such as a missing library or microphone.

**Line 106:** `self.show("Jarvis", f"The wake word isn't working: {error}")`  
Shows the problem in the chat.

**Line 109:** `class Api(web.Api):`  
Makes a new version of the functions the web page can call.

**Line 110:** `def __init__(self, brain, config):`  
Sets it up with the brain and your settings.

**Line 111:** `super().__init__(brain)`  
Runs the original setup.

**Line 112:** `self._config = config`  
Remembers the settings.

**Line 114:** `def settings(self):`  
Starts the function that sends settings to the settings panel.

**Line 115:** `return {**self._config, "key": "", "has_key": bool(hud.API_KEY), "model": hud.MODEL}`  
Returns them, but never the key itself, only whether one exists.

**Line 117:** `def save(self, new):`  
Starts the function that saves the settings panel.

**Line 118:** `for item in DEFAULTS:`  
Goes through each known setting.

**Line 119:** `if item in new and (item != "key" or new[item]):`  
Accepts a new value, but ignores an empty key so your old one survives.

**Line 120:** `self._config[item] = new[item]`  
Stores the new value.

**Line 121:** `CONFIG.write_text(json.dumps(self._config))`  
Writes all settings to the file.

**Line 122:** `use(self._config)`  
Applies them straight away.

**Line 124:** `def quit(self):`  
Starts the function behind the Quit button.

**Line 125:** `self._brain.quitting = True`  
Marks that this is a real exit.

**Line 126:** `web.window.destroy()`  
Closes the window.

**Line 129:** `def main():`  
Starts the main function that launches the app.

**Line 130:** `try:`  
Begins an attempt that might fail.

**Line 131:** `server = socket.create_server(("127.0.0.1", PORT))`  
Tries to claim the port, which succeeds only for the first copy.

**Line 132:** `except OSError:  # already running: just show that one`  
If the port is taken, Jarvis is already running.

**Line 133:** `socket.create_connection(("127.0.0.1", PORT), 2).close()`  
Pokes the running copy so it shows its window.

**Line 134:** `return`  
Ends this second copy.

**Line 135:** `config = load()`  
Reads your settings.

**Line 136:** `use(config)`  
Applies them.

**Line 137:** `brain = Brain()`  
Creates the brain.

**Line 138:** `if config["name"]:`  
Checks whether you entered a name.

**Line 139:** `brain.history = [{"role": "user", "parts": [{"text": f"My name is {config['name']}."}]},`  
Starts the AI's memory with a message saying your name.

**Line 140:** `{"role": "model", "parts": [{"text": "Got it."}]}]`  
Adds a pretend "Got it" reply so the memory reads like a conversation.

**Line 141:** `page = Path(__file__).with_name("jarvis_1.html")`  
Finds the web page file next to this one.

**Line 142:** `web.window = webview.create_window("Jarvis.1", str(page), js_api=Api(brain, config), width=1200,`  
Creates the Jarvis.1 window and connects the page to the Python functions.

**Line 143:** `height=760, min_size=(900, 600), background_color="#0b1014")`  
Sets the window's size, smallest size and background color.

**Line 145:** `def closing():  # the X hides Jarvis so he can still hear his name`  
Starts the function that runs when you press X.

**Line 146:** `if brain.quitting or not config["wake"]:`  
Checks whether this is a real exit, or the wake word is off.

**Line 147:** `brain.quitting = True`  
Marks Jarvis as closing.

**Line 148:** `return True`  
Allows the window to close.

**Line 149:** `threading.Timer(0.1, web.window.hide).start()`  
Otherwise, hides the window a moment later.

**Line 150:** `return False`  
Cancels the closing, so Jarvis keeps running.

**Line 152:** `def reopen():`  
Starts the function that answers when you open a second copy.

**Line 153:** `while True:`  
Repeats forever.

**Line 154:** `server.accept()[0].close()`  
Waits for the second copy to connect, then closes that connection.

**Line 155:** `show_window()`  
Shows the window.

**Line 157:** `web.window.events.closing += closing`  
Tells the window to use the closing function.

**Line 158:** `for job, args in ((brain.loop, ()), (brain.wake_loop, (config,)), (reopen, ())):`  
Goes through the three background jobs: replies, wake word and reopening.

**Line 159:** `threading.Thread(target=job, args=args, daemon=True).start()`  
Starts each job in its own thread.

**Line 160:** `brain.say(f"Jarvis point one ready. {config['name']}")`  
Says the greeting, with your name.

**Line 161:** `webview.start(private_mode=False)`  
Opens the window and keeps the app running. Saved page data, such as the theme, is kept.

**Line 164:** `if __name__ == "__main__":`  
Checks that this file was run directly.

**Line 165:** `try:`  
Begins an attempt that might fail.

**Line 166:** `main()`  
Starts the app.

**Line 167:** `except Exception as error:`  
Catches any error that would otherwise be invisible.

**Line 168:** `import ctypes`  
Loads a tool for calling Windows functions.

**Line 169:** `ctypes.windll.user32.MessageBoxW(0, str(error), "Jarvis.1 error", 16)`  
Shows the error in a Windows message box.
