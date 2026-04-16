import tkinter as tk
from tkinter import *
import cv2
from PIL import Image, ImageTk
import threading
import mediapipe as mp
import webbrowser
import subprocess
import speech_recognition as sr
import pyttsx3
import time
import os
import smtplib
import numpy as np

# OPTIONAL (GPT)
from openai import OpenAI

# ---------------- VOICE ----------------
engine = pyttsx3.init()
engine.setProperty('rate', 170)

voice_active = False  # 🔥 control flag

def speak(text):
    status_label.config(text="AI: " + text)
    chat_box.insert(END, "AI: " + text + "\n")
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        status_label.config(text="Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.listen(source)

        try:
            text = r.recognize_google(audio)
            chat_box.insert(END, "You: " + text + "\n")
            return text.lower()
        except:
            return ""

# ---------------- GPT ----------------
client = OpenAI(api_key="YOUR_OPENAI_API_KEY")

def gpt_reply(prompt):
    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content
    except:
        return "GPT error or API key missing"

# ---------------- CHATBOT ----------------
def chatbot_response(text):

    # -------- GPT --------
    if "gpt" in text:
        return gpt_reply(text)

    # -------- SEARCH --------
    if "search" in text:
        query = text.replace("search", "").strip()
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return f"Searching {query}"

    # -------- GOOGLE / YOUTUBE --------
    if "open google" in text:
        webbrowser.open("https://google.com")
        return "Opening Google"

    if "open youtube and search" in text:
        query = text.replace("open youtube and search", "").strip()
        if query:
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
            return f"Searching {query} on YouTube"

    if "open youtube" in text:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube"

    # -------- WINDOWS SETTINGS (FIX 🔥) --------
    if "open settings" in text or "settings" in text:
      subprocess.run("explorer ms-settings:", shell=True)
      return "Opening Settings"

    # -------- APPS --------
    if "open chrome" in text:
        try:
            subprocess.Popen("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
            return "Opening Chrome"
        except:
            webbrowser.open("https://google.com")
            return "Chrome not found, opening Google"

    if "open vscode" in text or "open vs code" in text:
        try:
          subprocess.run(["code"])
          return "Opening VS Code"
        except:
          subprocess.Popen(r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe")
        return "Opening VS Code"

    if "open calculator" in text:
        os.system("calc")
        return "Opening Calculator"

    if "open cmd" in text:
        os.system("start cmd")
        return "Opening CMD"

    # -------- FOLDERS --------
   # -------- FOLDERS (ALL FIXED) --------

    # -------- FOLDERS (FINAL FIX) --------
    if "open downloads" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Downloads"))
        return "Opening Downloads"

    if "open desktop" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Desktop"))
        return "Opening Desktop"

    if "open documents" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Documents"))
        return "Opening Documents"
    
    if "open pictures" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Pictures"))
        return "Opening Pictures"

    if "open music" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Music"))
        return "Opening Music"

    if "open videos" in text:
        os.startfile(os.path.join(os.environ["USERPROFILE"], "Videos"))
        return "Opening Videos"        
    # -------- SYSTEM --------
    if "shutdown" in text:
        os.system("shutdown /s /t 5")
        return "Shutting down"

    if "restart" in text:
        os.system("shutdown /r /t 5")
        return "Restarting"

    if "lock" in text:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Locking system"

    # -------- TIME --------
    if "time" in text:
        return time.strftime("%H:%M:%S")

    if "date" in text:
        return time.strftime("%d %B %Y")

    # -------- FUN --------
    if "joke" in text:
        return "Why programmers prefer dark mode? Because light attracts bugs!"

    # -------- SMART OPEN (LAST FALLBACK ⚠️) --------
    if text.startswith("open "):
        site = text.replace("open", "").strip()

        # prevent settings override
        if "settings" in site:
            subprocess.Popen("start ms-settings:", shell=True)
            return "Opening Settings"

        if "." not in site:
            site += ".com"

        webbrowser.open(f"https://{site}")
        return f"Opening {site}"

    if "exit" in text:
        return "exit"

    return "Try: open chrome, search AI, or say joke"

# ---------------- VOICE LOOP ----------------
def voice_loop():
    global voice_active

    while voice_active:
        text = listen()

        if text:
            reply = chatbot_response(text)

            if reply == "exit":
                speak("Goodbye")
                root.destroy()
                break

            speak(reply)

# ---------------- BUTTON FUNCTIONS ----------------
def start_voice():
    global voice_active
    voice_active = True
    threading.Thread(target=voice_loop, daemon=True).start()
    speak("Voice assistant activated")

def stop_voice():
    global voice_active
    voice_active = False
    speak("Voice assistant stopped")

# ---------------- GESTURE ----------------
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path="hand_landmarker.task")
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)

def count_fingers(landmarks):
    tips = [8, 12, 16, 20]
    fingers = []

    if landmarks[4].x < landmarks[2].x:
        fingers.append(1)
    else:
        fingers.append(0)

    for tip in tips:
        fingers.append(1 if landmarks[tip].y < landmarks[tip-2].y else 0)

    return fingers.count(1)

def gesture_control():
    cap = cv2.VideoCapture(0)
    last = -1

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = detector.detect(mp_image)

        if result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:
                fingers = count_fingers(hand_landmarks)

                if fingers != last:
                    if fingers == 1:
                        subprocess.Popen("notepad")
                    if fingers == 2:
                        webbrowser.open("https://google.com")
                    last = fingers

        cv2.imshow("Gesture", frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

def start_camera():
    threading.Thread(target=gesture_control).start()

# ---------------- BACKGROUND ----------------
def play_background():
    cap = cv2.VideoCapture("background.mp4")

    def update():
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()

        frame = cv2.resize(frame, (1600, 1200))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)

        video_label.imgtk = imgtk
        video_label.config(image=imgtk)

        video_label.after(30, update)

    update()

# ---------------- UI ----------------
root = tk.Tk()
root.title("AI Assistant")
root.geometry("800x500")

video_label = Label(root)
video_label.place(x=0, y=0, relwidth=1, relheight=1)

play_background()

status_label = Label(root, text="Ready", bg="black", fg="white")
status_label.pack(pady=10)

chat_box = Text(root, height=8, bg="black", fg="white")
chat_box.pack(fill=X)

bottom_frame = Frame(root, bg="black")
bottom_frame.pack(side=BOTTOM, fill=X)

btn_style = {
    "font": ("Arial", 12, "bold"),
    "fg": "white",
    "bg": "black",
    "bd": 0,
    "cursor": "hand2",
    "padx": 20,
    "pady": 10
}

Button(bottom_frame, text="Start Voice", command=start_voice, **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Stop Voice", command=stop_voice, **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Start Camera", command=start_camera, **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Exit", command=root.destroy, **btn_style).pack(side=LEFT, expand=True)

root.mainloop()