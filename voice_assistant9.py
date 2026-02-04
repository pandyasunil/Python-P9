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

# 🎧 Listen for voice input
def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        update_display("Listening...")
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        update_display(f"You said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Speech service is down.")
        return ""

def play_music():
    music_folder = "D:\music\Shree Hanuman Chalisa - 64Kbps-(Mr-Jat.in).mp3"  # Change to your actual music folder
    try:
        os.startfile(music_folder)
        return "Playing music from your library."
    except:
        return "Couldn't open your music folder."
 
import asyncio
from winsdk.windows.devices import radios

#bluetooth turn off defination 

def turn_off_bluetooth():
    async def bluetooth_power(turn_on):
        all_radios = await radios.Radio.get_radios_async()
        for this_radio in all_radios:
            if this_radio.kind == radios.RadioKind.BLUETOOTH:
                await this_radio.set_state_async(
                    radios.RadioState.ON if turn_on else radios.RadioState.OFF
                )
    asyncio.run(bluetooth_power(False))

import asyncio
from winsdk.windows.devices import radios

#bluetooth turn on defination 

def turn_on_bluetooth():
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

# wifi turn on off fun defination 
from pywifi import ControlPeripheral

# def turn_off_wifi():
        # ControlPeripheral().disable()
    # speak("Wi-Fi has been turned off.")

# def turn_on_wifi():
    # ControlPeripheral().enable()
    # speak("Wi-Fi has been turned on.")
 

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
    elif "turn off Wi-Fi" in command:
        turn_off_wifi()
        speak("wifi has been turned off.")   
    elif "turn on Wi-Fi" in command:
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

# 🕵️ Wake word listener
def wake_word_listener():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        while True:
            update_display("Waiting for wake word...")
            audio = recognizer.listen(source)
            try:
                trigger = recognizer.recognize_google(audio).lower()
                update_display(f"Heard: {trigger}")
                if "hey pandya" in trigger:
                    speak("I'm listening...")
                    assistant_loop()
                    break
            except sr.UnknownValueError:
                continue
            except sr.RequestError:
                speak("Wake word service is down.")
                time.sleep(2)

# 🚀 Launch assistant in background thread
def start_assistant():
    threading.Thread(target=wake_word_listener, daemon=True).start()

# 🖼️ GUI Setup
root = tk.Tk()
root.title("Pandya Assistant")
root.geometry("500x400")

output_box = tk.Text(root, wrap=tk.WORD, font=("Consolas", 12), bg="#f0f0f0")
output_box.pack(expand=True, fill=tk.BOTH)
output_box.config(state=tk.DISABLED)

# 🟢 Start assistant after GUI loads
root.after(1000, lambda: [speak("Assistant is ready. Say 'Hey Pandya' to begin."), start_assistant()])

root.mainloop()