import os
import webbrowser
import subprocess
import pyautogui
from urllib.parse import quote_plus
from datetime import datetime
import time
import pygetwindow as gw
import speech_recognition as sr
asleep = False
quit_requested = False
quit_after_reply = False
APPS = {
    "chrome": "chrome",
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "settings": "ms-settings:",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "command prompt": "cmd.exe",
}
def speak(text):
    command = ("Add-Type -AssemblyName System.Speech; "
               "(New-Object System.Speech.Synthesis.SpeechSynthesizer)"
               ".Speak('" + text + "')")
    subprocess.run(["powershell", "-NoProfile", "-command", command],
                   creationflags=0x08000000)
def has(title, name):
    title = title.lower()
    if name != "chrome":
        title = title.replace("google chrome", "")
    return name in title
def focus(name):
    active = gw.getActiveWindow()
    if active and name in active.title.lower():
        return True
    for window in gw.getAllWindows():
        if has(window.title, name):
            window.minimize()
            window.restore()
            time.sleep(0.5)
            active = gw.getActiveWindow()
            return active is not None and has(active.title, name)
    return False
def search(query):
    if focus("youtube"):
        url = "https://youtube.com/results?search_query="
    else:
        url = "https://www.google.com/search?q="
        if not focus("chrome"):
            webbrowser.open(url + quote_plus(query))
            return
    pyautogui.hotkey("ctrl", "l")
    pyautogui.write(url + quote_plus(query))
    pyautogui.press("enter")
def close(name):
    if name == "tab":
        if focus("chrome"):
            pyautogui.hotkey("ctrl", "w")
            return True
    elif name in ("youtube", "google"):
        if focus(name):
            pyautogui.hotkey("ctrl", "w")
            return True
    elif name and focus(name):
        pyautogui.hotkey("alt", "f4")
        return True
    
    print("I couldn't find", name)
    return False
def exit_video():
    if focus("youtube"):
        pyautogui.press("esc")
        pyautogui.hotkey("alt", "left")
        return True
    return False
def open_app(name):
    name = name.replace("the ", "").replace(" app", "").strip()
    target = APPS.get(name)
    if target is None:
        return False
    try:
        os.startfile(target)
    except OSError:
        return False
    return True
def screenshot():
    folder = os.path.join(os.path.expanduser("~"), "Pictures")
    os.makedirs(folder, exist_ok=True)
    name = datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    pyautogui.screenshot(os.path.join(folder, name))
def run_command(text):
    global asleep, quit_after_reply
    if "go to sleep" in text or text in ("sleep", "sleep mode"):
        asleep = True
        return "Going to sleep, sir."
    elif text in ("shut down", "quit", "goodbye", "ahutdown", "good bye") or "shut down misfit" in text:
        quit_after_reply = True
        return "Shutting down. sir. Goodbye."
    elif "open youtube" in text:
        webbrowser.open("https://www.youtube.com")
        return "Sure, sir."
    elif "open google" in text:
        webbrowser.open("https://www.google.com")
        return "Right away, sir."
    elif "new tab" in text:
        if focus("chrome"):
            pyautogui.hotkey("ctrl", "t")
        else:
            webbrowser.open("https://www.google.com")
        return "New tab, sir."
    elif text.startswith("open"):
        if open_app(text.replace("open ", "", 1)):
            return "Right away, sir."
        return "I do not know that app, sir."
    elif "screenshot" in text:
        screenshot()
        return "Screenshot saved, sir."
    elif "what time" in text or text == "time":
        now = datetime.now().strftime("%I%M%p").lstrip("0")
        return "It is " + now + ", sir."
    elif text in ("exit video", "close video"):
        if exit_video():
            return "Done, sir."
        return "I could not find YouTube, sir."
    elif text.startswith("search"):
        search(text.replace("search ", "", 1).removeprefix("for "))
        return "On it, sir."
    elif text.startswith(("close ", "exit ")):
        if close(text.split(" ", 1)[1]):
            return "Done, sir."
        return "I could not find that, sir."
    elif text.startswith(("pause", "play", "resume")):
        if focus("youtube"):
            pyautogui.press("k")
        else:
            pyautogui.press("playpause")
        return "done, sir."
    elif "volume up" in text:
        pyautogui.press("volumeup", presses=5)
        return "Louder, sir."
    elif "volume down" in text:
        pyautogui.press("volumedown", presses=5)
        return "Quiter, sir."
    return None
def heard(recognizer, audio):
    global asleep, quit_requested, quit_after_reply
    try:
        text = recognizer.recognize_google(audio).lower()
    except sr.UnknownValueError:
        return
    except sr.RequestError:
        print("Voice needs an internet connection")
        return
    print("You said:", text)
    if asleep:
        if "wake up" in text:
            asleep = False
            speak ("welcome back, sir.")
            return
    for name in ("misfit", "miss fit", "mis fit", "my sweet"):
        if name in text:
            text = text.split(name, 1)[1].strip(" ,")
            break
    reply = run_command(text)
    if reply:
        speak(reply)
    if quit_after_reply:
        quit_requested = True
def start_listening():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    with mic as source:
        print("Stay quiet for a second...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
    recognizer.pause_threshold = 1.2
    print("Listening!")
    return recognizer.listen_in_background(mic, heard, phrase_time_limit=10)
