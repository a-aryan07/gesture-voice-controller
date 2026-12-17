import os
import voice
import math
import pyautogui
import urllib.request
import time
import cv2
from collections import deque
import pygetwindow as gw
import mediapipe as mp
MODEL = "hand_landmarker.task"
URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
       "hand_landmarker/float16/latest/hand_landmarker.task")
if not os.path.exists(MODEL):
    print("downloading hand model...")
    urllib.request.urlretrieve(URL, MODEL)
options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1)
camera = cv2.VideoCapture(0)
lost_frames = 0
timestamp = 0
pinching = False
dragging = False
swipe_x = deque(maxlen = 12)
swipe_cooldown = 0
title = "Hand tracking (press q to quit)"
double_pinching = False
tracking_on = True
fist_frames = 0
right_pinching = False
screen_w, screen_h = pyautogui.size()
mouse_x, mouse_y = pyautogui.position()
pyautogui.PAUSE = 0
def spread(hand, a, b, w, h):
    return math.dist((hand[a].x * w, hand[a].y * h), (hand[b].x * w, hand[b].y * h))
def swipe_direction(xs):
    if len(xs) < xs.maxlen:
        return 0
    moved = xs[-1] - xs[0]
    if moved > 0.12:
        return 1
    if moved < -0.12:
        return -1
    return 0
def do_swipe(direction):
    window = gw.getActiveWindow()
    in_chrome = window and "chrome" in window.title.lower()
    if in_chrome and direction > 0:
        pyautogui.hotkey("ctrl", "tab")
    elif in_chrome:
        pyautogui.hotkey("ctrl", "shift", "tab")
    else:
        pyautogui.press("right" if direction > 0 else "left")
voice.start_listening()
with mp.tasks.vision.HandLandmarker.create_from_options(options) as detector:
    while True:
        ok, frame = camera.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp +=33
        result = detector.detect_for_video(image, timestamp)
        height, width = frame.shape[:2]
        swipe_cooldown = max(0, swipe_cooldown - 1)
        for hand in result.hand_landmarks:
            for number, point in enumerate(hand):
                position = (int(point.x * width), int(point.y * height))
                size = 12 if number == 8 else 5
                cv2.circle(frame, position, size, (255, 255, 0), -1)
            fist = (not pinching and
                    all(hand[tip].y > hand[joint].y
                        for tip, joint in ((8, 6), (12, 10), (16, 14), (20, 18))))
            fist_frames = fist_frames + 1 if fist else 0
            if fist_frames == 30:
                tracking_on = not tracking_on
            if not tracking_on:
                cv2.putText(frame, "PAUSED - hold a fist to resume", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                continue
            pointing = (not pinching
                         and spread(hand, 8, 0, width, height) > spread(hand, 6, 0, width, height) * 1.15
                         and all(spread(hand, t, 0, width, height) < spread(hand, j, 0, width, height) * 1.05
                                 for t, j in ((12, 10), (16, 14), (20, 18)))
                         and spread(hand, 4, 8, width, height) > spread(hand, 0, 9, width, height) * 0.5)
            print("pointing:", pointing, "x:", round(hand[9].x, 2))
            if pointing:
                lost_frames = 0
                swipe_x.append(hand[9].x)
                direction = swipe_direction(swipe_x)
                if direction and swipe_cooldown == 0:
                    do_swipe(direction)
                    swipe_cooldown = 30
                    swipe_x.clear()
                cv2.putText(frame, "SWIPE MODE", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                continue
            lost_frames += 1
            if swipe_x and lost_frames <= 8:
                swipe_x.append(hand[9].x)
                direction = swipe_direction(swipe_x)
                if direction and swipe_cooldown == 0:
                    do_swipe(direction)
                    swipe_cooldown = 30
                    swipe_x.clear()
            elif lost_frames > 8:
                swipe_x.clear()
            swipe_x.clear()
            knuckle = hand[5]
            target_x = (knuckle.x - 0.2) / 0.6 * screen_w
            target_y = (knuckle.y - 0.2) / 0.6 * screen_h
            target_x = max(5, min(screen_w - 5, target_x))
            target_y = max(5, min(screen_h - 5, target_y))
            mouse_x += (target_x - mouse_x) * 0.3
            mouse_y += (target_y - mouse_y) * 0.3
            pyautogui.moveTo(mouse_x, mouse_y)
            thumb, index, wrist, middle = [
                (int(hand[i].x * width), int(hand[i].y * height))
                for i in (4, 8, 0, 9)]
            gap = math.dist(thumb, index)
            palm = math.dist(wrist, middle)
            try:
                wx, wy, ww, wh = cv2.getWindowImageRect(title)
            except cv2.error:
                wx, wy, ww, wh = -1000, -1000, 0, 0
            over_camera = (wx - 10 <= mouse_x <= wx + ww + 10
                           and wy - 50 <= mouse_y <= wy + wh + 10)

            if gap < palm * 0.25 and not pinching:
                if over_camera:
                    pyautogui.click()
                    dragging = False
                else:
                    pyautogui.mouseDown()
                    dragging = True
                pinching = True
            elif gap > palm * 0.4 and pinching:
                if dragging:
                    pyautogui.mouseUp()
                    dragging = False
                pinching = False
            ring_tip = (int(hand[16].x * width), int(hand[16].y * height))
            ring_gap = math.dist(thumb, ring_tip)
            if ring_gap < palm * 0.25 and not right_pinching:
                pyautogui.rightClick()
                right_pinching = True
            elif ring_gap > palm * 0.4:
                right_pinching = False
            middle_tip = (int(hand[12].x * width), int(hand[12].y * height))
            middle_gap = math.dist(thumb, middle_tip)
            if middle_gap < palm * 0.25 and not double_pinching:
                pyautogui.doubleClick()
                double_pinching = True
            elif middle_gap > palm * 0.4:
                double_pinching = False
                peace = (hand[8].y < hand[6].y and hand[12].y > hand[10].y
                         and hand[16].y > hand[14].y and hand[20].y > hand[18].y)
                if peace and knuckle.y < 0.4:
                    pyautogui.scroll(60)
                elif peace and knuckle.y > 0.6:
                    pyautogui.scroll(-60)
        if pinching and not result.hand_landmarks:
            if dragging:
                pyautogui.mouseUp()
                dragging = False
            pinching = False
        cv2.imshow(title, frame)
        if cv2.waitKey(1) & 0xFF == ord("q") or voice.quit_requested:
            break

camera.release()
cv2.destroyAllWindows()
        
