import speech_recognition as sr
import pyttsx3
import threading
import time
from datetime import datetime
import tkinter as tk
import webbrowser
import os
import subprocess
import pyautogui
import sounddevice as sd
import numpy as np
from io import BytesIO
from PIL import Image, ImageDraw, ImageTk
import cv2
import mediapipe as mp

# Global variables for camera detection
face_detected = False
camera_enabled = True
hand_gesture_enabled = True


# Audio configuration for Windows native input
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 1024

# 📷 Camera-based face detection
def camera_face_detector():
    """Detects when user is in front of camera and auto-activates assistant"""
    global face_detected, camera_enabled
    
    try:
        # Load cascade classifier for face detection
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Open camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            update_display("❌ Camera not found or not accessible")
            return
        
        update_display("✓ Camera initialized for face detection")
        
        last_activation = time.time()
        activation_cooldown = 5  # Wait 5 seconds before re-activating
        
        while camera_enabled:
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Resize frame for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) > 0:
                if not face_detected:
                    face_detected = True
                    current_time = time.time()
                    
                    # Auto-activate assistant when face detected
                    if current_time - last_activation > activation_cooldown:
                        update_display("[CAMERA] Welcome! Face detected - starting assistant...")
                        speak("Welcome back! I'm listening for your commands now.")
                        indicator.config(text="👤 AUTO ACTIVATED", fg="#FF6600")
                        root.update()
                        
                        # Start listening for commands
                        assistant_loop()
                        last_activation = current_time
                    else:
                        update_display("[CAMERA] Face detected - say 'Sunil' or wait for auto-activation")
                        indicator.config(text="👤 FACE DETECTED", fg="#FFAA00")
                        root.update()
            else:
                if face_detected:
                    face_detected = False
                    update_display("[CAMERA] No face detected - entering standby")
                    indicator.config(text="● STANDBY", fg="#00FF00")
                    root.update()
        
        cap.release()
    except Exception as e:
        update_display(f"Camera error: {e}")
        camera_enabled = False

# 👋 Hand gesture detection for "bye" command
def hand_gesture_detector():
    """Detects waving hand gesture to close application"""
    global hand_gesture_enabled
    
    try:
        from mediapipe import solutions as mp_solutions
        from mediapipe.framework.formats import landmark_pb2
        
        mp_hands = mp_solutions.hands
        mp_drawing = mp_solutions.drawing_utils
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return
        
        with mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7
        ) as hands:
            wave_counter = 0
            last_x = None
            
            while hand_gesture_enabled and cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    continue
                
                frame = cv2.flip(frame, 1)
                h, w, c = frame.shape
                results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Get wrist position (first landmark)
                        wrist = hand_landmarks.landmark[0]
                        current_x = wrist.x
                        
                        # Detect left-right waving motion
                        if last_x is not None:
                            # If hand moves significantly left/right = wave detected
                            if abs(current_x - last_x) > 0.15:
                                wave_counter += 1
                                
                                # If wave motion detected multiple times = bye gesture
                                if wave_counter >= 3:
                                    update_display("[GESTURE] Bye wave detected! Closing application...")
                                    speak("Goodbye! See you soon!")
                                    time.sleep(1)
                                    root.quit()
                                    return
                        
                        last_x = current_x
                else:
                    wave_counter = 0
                    last_x = None
        
        cap.release()
    except Exception as e:
        pass

# Create AI Robot image
def create_robot_image(size=100):
    """Create a simple AI robot image"""
    img = Image.new('RGB', (size, size), color='white')
    draw = ImageDraw.Draw(img)
    
    # Robot body (rectangle)
    draw.rectangle([20, 30, 80, 70], fill='#00AA00', outline='#000000', width=2)
    
    # Robot head (circle)
    draw.ellipse([30, 10, 70, 30], fill='#00CC00', outline='#000000', width=2)
    
    # Left eye
    draw.ellipse([40, 14, 48, 22], fill='#0000FF')
    draw.ellipse([42, 16, 46, 20], fill='white')
    
    # Right eye
    draw.ellipse([52, 14, 60, 22], fill='#0000FF')
    draw.ellipse([54, 16, 58, 20], fill='white')
    
    # Mouth
    draw.line([42, 25, 58, 25], fill='#000000', width=2)
    
    # Left arm
    draw.rectangle([10, 40, 20, 50], fill='#00AA00', outline='#000000', width=2)
    
    # Right arm
    draw.rectangle([80, 40, 90, 50], fill='#00AA00', outline='#000000', width=2)
    
    return ImageTk.PhotoImage(img)

# 🔊 Text-to-speech
def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    update_display(f"Assistant: {text}")

# 🖥️ Update GUI text
def update_display(text):
    output_box.config(state=tk.NORMAL)
    output_box.insert(tk.END, text + "\n")
    output_box.config(state=tk.DISABLED)
    output_box.see(tk.END)

# 🎧 Listen for voice input using Windows native audio
def listen():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 1500  # Increased sensitivity (lower = more sensitive)
    recognizer.dynamic_energy_threshold = True
    
    try:
        update_display("Listening... (speak now)")
        # Record audio using sounddevice (Windows native)
        print("Recording audio...", flush=True)
        audio_data = sd.rec(int(SAMPLE_RATE * 15), samplerate=SAMPLE_RATE, 
                           channels=CHANNELS, dtype=np.int16)
        sd.wait()  # Wait for recording to finish
        
        # Convert to AudioData format for Google Speech API
        audio_bytes = audio_data.tobytes()
        audio = sr.AudioData(audio_bytes, SAMPLE_RATE, 2)
        
    except Exception as e:
        update_display(f"❌ Microphone error: {e}")
        speak("Microphone not available.")
        update_status(error=True)
        return ""
    
    try:
        command = recognizer.recognize_google(audio)
        update_display(f"✓ You said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        update_display("❌ Could not understand audio")
        speak("Sorry, I didn't catch that.")
        update_status(error=True)
        return ""
    except sr.RequestError as e:
        update_display(f"❌ Speech API error: {e}")
        speak("Speech service is down. Check internet connection.")
        update_status(error=True)
        return ""

def play_music():
    music_folder = "D:\music\Shree Hanuman Chalisa - 64Kbps-(Mr-Jat.in).mp3"  # Change to your actual music folder
    try:
        os.startfile(music_folder)
        return "Playing music from your library."
    except:
        return "Couldn't open your music folder."
 
# Bluetooth control - optional dependency
try:
    import asyncio
    from winsdk.windows.devices import radios
    BLUETOOTH_AVAILABLE = True
except ImportError:
    BLUETOOTH_AVAILABLE = False

def turn_off_bluetooth():
    if not BLUETOOTH_AVAILABLE:
        speak("Bluetooth control not available. Please install winsdk.")
        return
    async def bluetooth_power(turn_on):
        all_radios = await radios.Radio.get_radios_async()
        for this_radio in all_radios:
            if this_radio.kind == radios.RadioKind.BLUETOOTH:
                await this_radio.set_state_async(
                    radios.RadioState.ON if turn_on else radios.RadioState.OFF
                )
    asyncio.run(bluetooth_power(False))

def turn_on_bluetooth():
    if not BLUETOOTH_AVAILABLE:
        speak("Bluetooth control not available. Please install winsdk.")
        return
    async def bluetooth_power(turn_on):
        all_radios = await radios.Radio.get_radios_async()
        for this_radio in all_radios:
            if this_radio.kind == radios.RadioKind.BLUETOOTH:
                await this_radio.set_state_async(
                    radios.RadioState.ON if turn_on else radios.RadioState.OFF
                )
    asyncio.run(bluetooth_power(True))


# import asyncio
# from winsdk.windows.devices import radios

# def set_bluetooth_power(turn_on: bool):
    # async def bluetooth_power():
        # all_radios = await radios.Radio.get_radios_async()
        # for this_radio in all_radios:
            # if this_radio.kind == radios.RadioKind.BLUETOOTH:
                # await this_radio.set_state_async(
                    # radios.RadioState.ON if turn_on else radios.RadioState.OFF
                # )
    # asyncio.run(bluetooth_power())

# Wi-Fi control using netsh (Windows native command)
def turn_off_wifi():
    subprocess.run("netsh interface set interface 'Wi-Fi' disabled", shell=True)

def turn_on_wifi():
    subprocess.run("netsh interface set interface 'Wi-Fi' enabled", shell=True)
 
#volume control

def increase_volume():
    pyautogui.press("volumeup")

def decrease_volume():
    pyautogui.press("volumedown") 

#lock pc

def lock_pc():
    subprocess.call(["rundll32.exe", "user32.dll,LockWorkStation"])

#youtube control : open it and click on voice butoon

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
import time

def open_youtube_and_click_voice():
    # Replace with your actual path to chromedriver
    driver_path = "C:\\Path\\To\\chromedriver.exe"
    service = Service(driver_path)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=service, options=options)
    driver.get("https://www.youtube.com/")
    time.sleep(3)  # Wait for page to load

    try:
        mic_button = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Search with your voice']")
        mic_button.click()
    except Exception as e:
        print("Mic button not found:", e)


 
# 🧠 Handle commands
def handle_command(command):
    if "hello" in command:
        speak("Hi there! How can I help you?")
    elif "time" in command:
        now = datetime.now().strftime("%H:%M")
        speak(f"The time is {now}")
    elif "play music" in command:
        response = play_music()
    elif "open spotify" in command:
        webbrowser.open("https://open.spotify.com")
        response = "Opening Spotify"
    elif "open youtube" in command or "youtube" in command:
        webbrowser.open("https://www.youtube.com/")
        response = "Opening Youtube"
    elif "turn off bluetooth" in command:
        turn_off_bluetooth()
        speak("Bluetooth has been turned off.") 
    elif "turn on bluetooth" in command:
        turn_on_bluetooth()
        speak("Bluetooth has been turned on.")   
    elif "turn off wifi" in command or "turn off wi-fi" in command:
        turn_off_wifi()
        speak("wifi has been turned off.")   
    elif "turn on wifi" in command or "turn on wi-fi" in command:
        turn_on_wifi()
        speak("wifi has been turned on.")
    elif "increase volume" in command:
        increase_volume()
        speak("Volume increased.")
    elif "decrease volume" in command:
        decrease_volume()
        speak("Volume decreased.")   
    elif "lock pc" in command:
        lock_pc()
        speak("Locking your computer now.")        
    elif "exit" in command or "stop" in command or "bye" in command or "ok" in command or "Thank u" in command or "Thanks" in command: 
        speak("Goodbye!")
        return False
    else:
        speak("I'm not sure how to respond to that.")
    return True

# 🔁 Main assistant loop
def assistant_loop():
    while True:
        command = listen()
        if not handle_command(command):
            break

# 🕵️ Wake word listener using Windows native audio
def wake_word_listener():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 1500  # Increased sensitivity (lower = more sensitive)
    recognizer.dynamic_energy_threshold = True
    
    try:
        update_display("Microphone ready. Waiting for wake word 'Sunil'...")
        while True:
            try:
                # Record 10 seconds of audio using sounddevice
                print("Recording for wake word detection...", flush=True)
                audio_data = sd.rec(int(SAMPLE_RATE * 10), samplerate=SAMPLE_RATE, 
                                   channels=CHANNELS, dtype=np.int16)
                sd.wait()
                
                # Convert to AudioData
                audio_bytes = audio_data.tobytes()
                audio = sr.AudioData(audio_bytes, SAMPLE_RATE, 2)
                
                trigger = recognizer.recognize_google(audio).lower()
                update_display(f"Heard: {trigger}")
                if "sunil" in trigger:
                    speak("I'm listening...")
                    assistant_loop()
                    break
            except sr.UnknownValueError:
                continue
            except sr.RequestError:
                speak("Wake word service is down.")
                time.sleep(2)
    except sr.RequestError as e:
        update_display(f"Microphone initialization error: {e}")
        speak("Could not initialize microphone.")

# 🚀 Launch assistant in background thread
def start_assistant():
    # Start camera face detection in background
    threading.Thread(target=camera_face_detector, daemon=True).start()
    # Start hand gesture detection for "bye" command
    threading.Thread(target=hand_gesture_detector, daemon=True).start()
    # Start voice wake word listener
    threading.Thread(target=wake_word_listener, daemon=True).start()

# 🖼️ GUI Setup
root = tk.Tk()
root.title("Sunil - AI Voice Assistant")
root.geometry("700x600")
root.configure(bg="#1a1a1a")

# Top header frame with robot image and status
header_frame = tk.Frame(root, bg="#222222", height=120)
header_frame.pack(side=tk.TOP, fill=tk.X)
header_frame.pack_propagate(False)

# Create and display robot image
try:
    robot_image = create_robot_image(100)
    robot_label = tk.Label(header_frame, image=robot_image, bg="#222222")
    robot_label.image = robot_image  # Keep reference
    robot_label.pack(side=tk.LEFT, padx=15, pady=10)
except:
    pass

# Status frame with listening indicator
status_frame = tk.Frame(header_frame, bg="#222222")
status_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Title label
title_label = tk.Label(status_frame, text="Sunil Assistant", font=("Arial", 18, "bold"), 
                       fg="#00FF00", bg="#222222")
title_label.pack(pady=5)

# Listening indicator light
indicator = tk.Label(status_frame, text="● STANDBY", font=("Consolas", 12, "bold"), 
                     fg="#00FF00", bg="#222222")
indicator.pack(pady=5)

# Output text box with dark theme
output_box = tk.Text(root, wrap=tk.WORD, font=("Consolas", 10), bg="#1a1a1a", 
                     fg="#00FF00", insertbackground="#00FF00")
output_box.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
output_box.config(state=tk.DISABLED)

# Function to update listening status with error handling
def update_status(listening=False, error=False):
    if error:
        # Error state - red with exclamation mark
        indicator.config(text="⚠️ ERROR", fg="#FF6600")
        root.update()
        time.sleep(2)  # Show error for 2 seconds
        indicator.config(text="● STANDBY", fg="#00FF00")
    elif listening:
        # Listening state - red microphone
        indicator.config(text="🎙️ LISTENING...", fg="#FF0000")
    else:
        # Standby state - green
        indicator.config(text="● STANDBY", fg="#00FF00")
    root.update()

# Modify listen() to show status
original_listen = listen
def listen_with_indicator():
    update_status(listening=True)
    result = original_listen()
    if result == "":  # Empty result means error already signaled
        pass
    else:
        update_status(listening=False)
    return result

listen = listen_with_indicator

# 🟢 Start assistant after GUI loads
root.after(1000, lambda: [speak("Assistant is ready. Say 'Sunil' to begin."), start_assistant()])

root.mainloop()