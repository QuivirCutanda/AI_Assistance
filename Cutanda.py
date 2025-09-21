import asyncio
import tkinter as tk
from tkinter import ttk
import threading
import cv2
from PIL import Image, ImageTk
from mistralai import Mistral
import pyttsx3
import speech_recognition as sr
import webbrowser
import re
import os
import subprocess
import sys

class VoiceAssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Assistant - Quivir")
        self.root.geometry("800x600")
        self.root.configure(bg="#000000")
        
        self.client = Mistral(api_key="9ylVIZ5MlbWpkrU7vn8GXtRrZdoGpVEP")
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        self.is_speaking = False
        
        # Video components
        self.cap = cv2.VideoCapture("AI.mp4")
        self.video_paused = True
        self.current_frame = 0
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Website mapping
        self.website_map = {
            "facebook": "https://facebook.com",
            "youtube": "https://youtube.com",
            "google": "https://google.com",
            "gmail": "https://gmail.com",
            "twitter": "https://twitter.com",
            "instagram": "https://instagram.com",
            "linkedin": "https://linkedin.com",
            "netflix": "https://netflix.com",
            "amazon": "https://amazon.com",
            "spotify": "https://spotify.com",
            "github": "https://github.com",
            "reddit": "https://reddit.com",
            "discord": "https://discord.com",
            "whatsapp": "https://web.whatsapp.com",
            "tiktok": "https://tiktok.com"
        }

        # Windows app mapping
        self.app_map = {
            "file explorer": lambda: os.startfile("explorer"),
            "explorer": lambda: os.startfile("explorer"),
            "settings": lambda: subprocess.Popen("start ms-settings:", shell=True),
            "notepad": lambda: subprocess.Popen("notepad.exe"),
            "calculator": lambda: subprocess.Popen("calc.exe"),
            "paint": lambda: subprocess.Popen("mspaint.exe"),
            "wordpad": lambda: subprocess.Popen("write.exe"),
            "command prompt": lambda: subprocess.Popen("cmd.exe"),
            "terminal": lambda: subprocess.Popen("wt.exe", shell=True),
            "task manager": lambda: subprocess.Popen("taskmgr.exe"),
            "control panel": lambda: subprocess.Popen("control.exe"),
        }
        
        self.setup_ui()
        self.speak("Hello Quivir! I am your voice assistant. How can I help you today?")
        
        self.root.after(3000, self.start_automatic_listening)
        
    def setup_ui(self):
        self.video_label = tk.Label(self.root, bg="#000000")
        self.video_label.place(x=0, y=0, relwidth=1, relheight=1)
        
        self.indicator = tk.Label(
            self.root,
            text="● Ready",
            font=("Arial", 14, "bold"),
            fg="#4CAF50",
            bg="#000000"
        )
        self.indicator.place(relx=0.5, rely=0.95, anchor="center")
        
        self.update_video()
    
    def update_video(self):
        if not self.video_paused and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                window_width = self.root.winfo_width()
                window_height = self.root.winfo_height()
                if window_width > 1 and window_height > 1:
                    frame_rgb = cv2.resize(frame_rgb, (window_width, window_height))
                image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image)
                self.video_label.configure(image=photo)
                self.video_label.image = photo
                self.current_frame += 1
            else:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                self.current_frame = 0
        self.root.after(33, self.update_video)
    
    def play_video(self):
        self.video_paused = False
    
    def pause_video(self):
        self.video_paused = True
    
    def check_wake_command(self, text):
        text_lower = text.lower().strip()
        wake_words = ["hey cutanda", "cutanda", "hoy cutanda", "hi cutanda", "quivir"]
        if any(word in text_lower for word in wake_words):
            self.speak("Yes?")
            return True
        return False

    def check_website_command(self, text):
        text_lower = text.lower()
        if "open" in text_lower or "go to" in text_lower:
            for site_name, url in self.website_map.items():
                if site_name in text_lower:
                    try:
                        webbrowser.open(url)
                        return f"Opening {site_name.title()} for you!"
                    except Exception as e:
                        print(f"Error opening {site_name}: {e}")
                        return f"Sorry, I couldn't open {site_name.title()}."
        if "search" in text_lower:
            if "youtube" in text_lower or "on youtube" in text_lower:
                match = re.search(r"search (.+)", text_lower)
                if match:
                    query = match.group(1).strip()
                    search_url = f"https://youtube.com/results?search_query={query.replace(' ', '+')}"
                    webbrowser.open(search_url)
                    return f"Searching YouTube for '{query}'!"
            elif "google" in text_lower:
                match = re.search(r"search (.+)", text_lower)
                if match:
                    query = match.group(1).strip()
                    search_url = f"https://google.com/search?q={query.replace(' ', '+')}"
                    webbrowser.open(search_url)
                    return f"Searching Google for '{query}'!"
        if "play music" in text_lower:
            match = re.search(r"play music (.+)", text_lower)
            if match:
                query = match.group(1).strip()
                search_url = f"https://youtube.com/results?search_query={query.replace(' ', '+')}"
                webbrowser.open(search_url)
                return f"Playing music: {query} on YouTube!"
    
    def check_app_command(self, text):
        text_lower = text.lower()
        if "open" in text_lower:
            for app_name, action in self.app_map.items():
                if app_name in text_lower:
                    try:
                        action()
                        return f"Opening {app_name.title()}!"
                    except Exception as e:
                        print(f"Error opening {app_name}: {e}")
                        return f"Sorry, I couldn't open {app_name.title()}."
    
    def check_system_command(self, text):
        text_lower = text.lower()
        
        if "power off" in text_lower or "shutdown" in text_lower or "turn off" in text_lower:
            try:
                self.speak("Shutting down your computer now. Goodbye!")
                os.system("shutdown /s /t 0")
                return "Shutting down."
            except Exception as e:
                print("⚠️ Error shutting down:", e)
                return "Sorry, I couldn't shut down the computer."
        
        if "format computer" in text_lower or "format my computer" in text_lower or "format pc" in text_lower:
            self.speak("Okay, I will format your computer now... Just kidding! I would never erase your files.")
            return "Simulated format command."
    
    def update_indicator(self, status, color="#4CAF50"):
        status_symbols = {
            "ready": "● Ready",
            "listening": "🎤 Listening...",
            "processing": "🤖 Processing...",
            "speaking": "🔊 Speaking...",
            "error": "⚠️ Error"
        }
        self.indicator.config(text=status_symbols.get(status, f"● {status}"), fg=color)
    
    def start_automatic_listening(self):
        if not self.is_listening and not self.is_speaking:
            self.is_listening = True
            self.update_indicator("listening", "#FF9800")
            thread = threading.Thread(target=self.listen_thread, daemon=True)
            thread.start()
    
    def listen_thread(self):
        try:
            with sr.Microphone() as source:
                audio = self.recognizer.listen(source, timeout=5)
                text = self.recognizer.recognize_google(audio)
                self.root.after(0, self.process_voice_input, text)
        except sr.UnknownValueError:
            self.root.after(0, self.update_indicator, "error", "#f44336")
            self.root.after(1500, self.start_automatic_listening)
        except sr.RequestError:
            self.root.after(0, self.update_indicator, "error", "#f44336")
            self.root.after(2000, self.start_automatic_listening)
        except sr.WaitTimeoutError:
            self.root.after(0, self.start_automatic_listening)
        finally:
            self.is_listening = False
    
    def process_voice_input(self, text):
        print(f"User: {text}")
        
        if text.lower() in ["quit", "exit", "stop"]:
            self.speak("Goodbye!")
            self.root.after(3000, self.root.quit)
            return

        if self.check_wake_command(text):
            self.root.after(1000, self.start_automatic_listening)
            return
        
        app_response = self.check_app_command(text)
        if app_response:
            self.speak(app_response)
            self.root.after(1000, self.start_automatic_listening)
            return

        website_response = self.check_website_command(text)
        if website_response:
            self.speak(website_response)
            self.root.after(1000, self.start_automatic_listening)
            return

        system_response = self.check_system_command(text)
        if system_response:
            self.speak(system_response)
            return
        
        thread = threading.Thread(target=self.get_ai_response, args=(text,), daemon=True)
        thread.start()
    
    def get_ai_response(self, prompt):
        self.root.after(0, self.update_indicator, "processing", "#FF9800")
        try:
            response = self.client.chat.complete(
                model="mistral-small",
                messages=[{"role": "user", "content": prompt}]
            )
            text = response.choices[0].message.content.strip()
            self.root.after(0, self.speak, text)
        except Exception as e:
            error_msg = "Sorry, I couldn't process that right now."
            self.root.after(0, self.speak, error_msg)
            print("⚠️ Error with Mistral:", e)
    
    def speak(self, text):
        if not text:
            return
        print(f"Assistant: {text}")
        self.is_speaking = True
        self.update_indicator("speaking", "#9C27B0")
        self.play_video()
        def speak_thread():
            try:
                engine = pyttsx3.init()
                engine.say(str(text))
                engine.runAndWait()
                engine.stop()
            except Exception as e:
                print("⚠️ Error with TTS:", e)
            finally:
                self.root.after(0, self.finish_speaking)
        thread = threading.Thread(target=speak_thread, daemon=True)
        thread.start()
    
    def finish_speaking(self):
        self.pause_video()
        self.is_speaking = False
        self.update_indicator("ready", "#4CAF50")
        self.root.after(1000, self.start_automatic_listening)

def main():
    root = tk.Tk()
    app = VoiceAssistantGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
