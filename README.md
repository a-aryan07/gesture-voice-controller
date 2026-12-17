# Hand Gesture and Voice Controller

Control your Windows laptop with your hand and your voice, no mouse needed. It uses your webcam to track your hand and your microphone to take voice commands, then talks back like a little assistant.

Built in Python as a learning project, using MediaPipe, OpenCV and PyAutoGUI.

## Features

### Hand gestures

| Gesture | What it does |
| --- | --- |
| Move your hand | Moves the cursor (it follows your index knuckle) |
| Pinch thumb and index finger | Click. Hold the pinch and move to drag |
| Thumb and ring finger | Right click |
| Thumb and middle finger | Double click |
| Peace sign, hand high or low | Scroll up or down |
| Point with only your index finger, then sweep sideways | Switch Chrome tabs (arrow keys elsewhere) |
| Hold a fist for 1 second | Pause or resume gesture control |

### Voice commands

Saying the name "MisFit" first is optional.

- "open YouTube", "open Google", "open calculator" (and other apps in the APPS list)
- "new tab", "search ...", "close tab", "close YouTube", "exit video"
- "pause", "play", "volume up", "volume down"
- "take a screenshot", "what time is it"
- "go to sleep" and "wake up"
- "shut down" or "goodbye" to quit

It answers out loud ("Sure, sir.") using the built-in Windows voice.

## Requirements

- Windows 10 or 11 (it uses Windows-only features)
- Python 3.12
- A webcam and a microphone
- An internet connection (voice recognition, and the first run downloads the hand model)

## Setup

Install the libraries, then run the program:

    pip install -r requirements.txt
    python hand_tracking.py

The first run downloads the hand model (hand_landmarker.task) next to the script. Press q in the camera window, close it, or say "shut down" to quit.

## Make it a normal app (optional)

Install PyInstaller, then build the app:

    pip install pyinstaller
    pyinstaller --noconsole --name HandControl --add-data "hand_landmarker.task:." --collect-all mediapipe --collect-all speech_recognition --hidden-import mediapipe.tasks.c hand_tracking.py

The app appears in dist/HandControl/. Keep the .exe inside its folder and make a shortcut to it.

## Files

- hand_tracking.py: the camera loop and all hand gestures
- voice.py: voice recognition, commands and spoken replies

## Tuning

Everything is a small number you can change:

- 0.25 and 0.4 (pinch distances): how close your fingers must be to count as a pinch
- 0.3 (cursor smoothing): higher is faster, lower is steadier
- maxlen=12 and 0.12 (swipe): how wide and fast a swipe must be
- fist_frames == 30 (about 1 second): how long to hold a fist

## Privacy

- Video is processed on your laptop and is never saved or sent anywhere.
- Voice is sent to Google's free speech recognition service to turn it into text. While the assistant is asleep it still listens for "wake up", so close the program for full silence.
- Screenshots are saved to your Pictures folder.

## Known limitations

- Windows only
- Tab switching works with Chrome
- Gesture detection can struggle in dim light
- One hand at a time

## Credits

- MediaPipe for hand tracking
- OpenCV for the camera
- PyAutoGUI for mouse and keyboard control
- SpeechRecognition for voice commands
