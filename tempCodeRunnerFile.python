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

# ---------------- CHAT HISTORY UI ----------------
def add_chat(user, bot):
    chat_box.insert(END, f"You: {user}\nAI: {bot}\n\n")
    chat_box.see(END)

# ---------------- GPT INTEGRATION ----------------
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

    if "gpt" in text:
        return gpt_reply(text)

    if "open youtube" in text:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube"

    if "open file manager" in text:
        os.startfile("C:/Users")
        return "Opening File Manager"

    if "open google" in text:
        webbrowser.open("https://google.com")
        return "Opening Google"

    if "time" in text:
        return time.strftime("%H:%M:%S")

    if "date" in text:
        return time.strftime("%d %B %Y")

    if "joke" in text:
        return "Why programmers prefer dark mode? Because light attracts bugs!"

    if "exit" in text:
        return "exit"

    return "Try GPT or another command"

def start_voice():
    text = listen()
    if text:
        reply = chatbot_response(text)

        if reply == "exit":
            speak("Goodbye")
            root.destroy()
            return

        speak(reply)

# ---------------- EMAIL SENDER ----------------
def send_email(to, subject, msg):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()

    server.login("your_email@gmail.com", "your_password")

    email_msg = f"Subject: {subject}\n\n{msg}"
    server.sendmail("your_email@gmail.com", to, email_msg)
    server.quit()

# ---------------- WAKE WORD SYSTEM ----------------
def wake_word():
    while True:
        text = listen()
        if "hey assistant" in text:
            speak("Yes Ronit, I'm here")

threading.Thread(target=wake_word, daemon=True).start()

# ---------------- FILE MANAGER CONTROL ----------------
def open_folder(path):
    subprocess.Popen(f'explorer "{path}"')

# ---------------- MEDIAPIPE ----------------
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
                        speak("Notepad")
                        subprocess.Popen("notepad")

                    if fingers == 2:
                        speak("Google")
                        webbrowser.open("https://google.com")

                    if fingers == 3:
                        speak("Settings")
                        subprocess.Popen("start ms-settings:", shell=True)

                    last = fingers

        cv2.imshow("Gesture Control", frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

def start_camera():
    threading.Thread(target=gesture_control).start()

# ---------------- BACKGROUND VIDEO ----------------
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
status_label.pack(side=TOP, pady=10)

chat_box = Text(root, height=8, bg="black", fg="white")
chat_box.pack(side=TOP, fill=X)

bottom_frame = Frame(root, bg="black")
bottom_frame.pack(side=BOTTOM, fill=X, pady=20)

btn_style = {
    "font": ("Arial", 12, "bold"),
    "fg": "white",
    "bg": "black",
    "bd": 0,
    "cursor": "hand2",
    "padx": 20,
    "pady": 10
}

Button(bottom_frame, text="Start Camera", command=start_camera, **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Voice Assistant", command=start_voice, **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Face Login (Disabled)", command=lambda: print("Face login disabled"), **btn_style).pack(side=LEFT, expand=True)
Button(bottom_frame, text="Exit", command=root.destroy, **btn_style).pack(side=LEFT, expand=True)

root.mainloop()