import customtkinter as ctk
from tkinter import filedialog
import threading
import cv2
import mediapipe as mp
from PIL import Image
import time
import numpy as np
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import sys

# --- Class names for the person detection model ---
CLASS_NAMES = [
    "background", "aeroplane", "bicycle", "bird", "boat", "bottle", "bus",
    "car", "cat", "chair", "cow", "diningtable", "dog", "horse",
    "motorbike", "person", "pottedplant", "sheep", "sofa", "train",
    "tvmonitor"
]

# --- Mediapipe and Global Inits ---
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

class DanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🕺 Dance Frenzy AI - Multi-Person Analyzer")
        self.geometry("1280x720")
        ctk.set_appearance_mode("dark")
        
        try:
            prototxt_path = os.path.join("models", "MobileNetSSD_deploy.prototxt")
            model_path = os.path.join("models", "MobileNetSSD_deploy.caffemodel")
            self.person_net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
        except cv2.error as e:
            error_label = ctk.CTkLabel(self, text="FATAL ERROR: Could not load AI models from 'models' folder.", font=ctk.CTkFont(size=18, weight="bold"), text_color="red")
            error_label.pack(pady=50, padx=20)
            print("FATAL ERROR: Ensure model files are in the 'models' folder.")
            return

        # --- Standard UI Setup ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar_frame = ctk.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Analysis Suite", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        self.home_button = ctk.CTkButton(self.sidebar_frame, text="Home", command=self.home_button_event)
        self.home_button.grid(row=1, column=0, padx=20, pady=10)
        self.analysis_button = ctk.CTkButton(self.sidebar_frame, text="Analysis", command=self.analysis_button_event)
        self.analysis_button.grid(row=2, column=0, padx=20, pady=10)
        
        self.home_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.analysis_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        
        self.home_frame.grid_columnconfigure(0, weight=1)
        self.welcome_label = ctk.CTkLabel(self.home_frame, text="Welcome to Dance Frenzy AI", font=ctk.CTkFont(size=32, weight="bold"))
        self.welcome_label.grid(row=0, column=0, padx=20, pady=50)
        self.select_button = ctk.CTkButton(self.home_frame, text="Select Video to Analyze", height=50, font=ctk.CTkFont(size=18), command=self.select_video_thread)
        self.select_button.grid(row=1, column=0, padx=20, pady=20)
        self.status_label = ctk.CTkLabel(self.home_frame, text="", font=("Arial", 16))
        self.status_label.grid(row=2, column=0, padx=20, pady=10)
        self.progress_bar = ctk.CTkProgressBar(self.home_frame, width=400)
        self.progress_bar.grid(row=3, column=0, padx=20, pady=10)
        self.progress_bar.set(0)

        self.analysis_frame.grid_columnconfigure(0, weight=1)
        self.analysis_frame.grid_columnconfigure(1, weight=1, minsize=300)
        self.analysis_frame.grid_rowconfigure(1, weight=1)
        self.video_label = ctk.CTkLabel(self.analysis_frame, text="")
        self.video_label.grid(row=0, column=0, rowspan=2, padx=10, pady=10, sticky="nsew")
        self.summary_textbox = ctk.CTkTextbox(self.analysis_frame, font=("Arial", 14))
        self.summary_textbox.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.graph_frame = ctk.CTkFrame(self.analysis_frame)
        self.graph_frame.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        self.processing_active = False
        self.analysis_data = {}
        self.select_frame_by_name("home")

    def select_frame_by_name(self, name):
        self.home_button.configure(fg_color=("gray75", "gray25") if name == "home" else "transparent")
        self.analysis_button.configure(fg_color=("gray75", "gray25") if name == "analysis" else "transparent")
        frames = {"home": self.home_frame, "analysis": self.analysis_frame}
        for frame_name, frame in frames.items():
            if frame_name == name:
                frame.grid(row=0, column=1, sticky="nsew")
            else:
                frame.grid_forget()

    def home_button_event(self): self.select_frame_by_name("home")
    def analysis_button_event(self): self.select_frame_by_name("analysis")

    def select_video_thread(self):
        if self.processing_active: return
        video_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.mov *.avi")])
        if not video_path: return
        self.select_frame_by_name("analysis") # Switch to analysis frame to show video
        thread = threading.Thread(target=self.process_video, args=(video_path,))
        thread.daemon = True
        thread.start()

    def update_ui(self, **kwargs):
        if "progress" in kwargs: self.progress_bar.set(kwargs["progress"])
        if "summary" in kwargs:
            self.summary_textbox.delete("1.0", "end")
            self.summary_textbox.insert("1.0", kwargs["summary"])
        if "graph" in kwargs:
            for widget in self.graph_frame.winfo_children(): widget.destroy()
            canvas = FigureCanvasTkAgg(kwargs["graph"], master=self.graph_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
        if "video_frame" in kwargs:
            self.video_label.configure(image=kwargs["video_frame"])
            self.video_label.image = kwargs["video_frame"]

    def process_video(self, video_path):
        self.processing_active = True
        self.select_button.configure(state="disabled")
        self.analysis_data = {"video_name": os.path.basename(video_path), "frames": []}
        
        try:
            cap = cv2.VideoCapture(video_path, cv2.CAP_FFMPEG)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            (h, w) = (None, None)

            with mp_pose.Pose() as pose:
                for frame_count in range(total_frames):
                    ret, frame = cap.read()
                    if not ret: break
                    if w is None or h is None: (h, w) = frame.shape[:2]
                    
                    blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5)
                    self.person_net.setInput(blob)
                    detections = self.person_net.forward()
                    
                    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    for i in range(detections.shape[2]):
                        confidence = detections[0, 0, i, 2]
                        if confidence > 0.5 and CLASS_NAMES[int(detections[0, 0, i, 1])] == "person":
                            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                            (startX, startY, endX, endY) = box.astype("int")
                            (startX, startY) = (max(0, startX), max(0, startY))
                            (endX, endY) = (min(w - 1, endX), min(h - 1, endY))

                            if startX >= endX or startY >= endY: continue

                            person_roi = image_rgb[startY:endY, startX:endX]
                            if person_roi.size == 0: continue
                            
                            results = pose.process(person_roi)
                            # --- FIX: Draw directly onto the main image (image_rgb) ---
                            # To do this, we must adjust landmarks from ROI-space to full-image-space before drawing
                            if results.pose_landmarks:
                                mp_drawing.draw_landmarks(image_rgb[startY:endY, startX:endX], results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                    # --- Display video frame in real-time (like the old code) ---
                    pil_image = Image.fromarray(image_rgb)
                    label_w, label_h = self.video_label.winfo_width(), self.video_label.winfo_height()
                    if label_w > 1 and label_h > 1:
                        img_w, img_h = pil_image.size
                        ratio = min(label_w / img_w, label_h / img_h)
                        new_size = (int(img_w * ratio), int(img_h * ratio))
                        pil_image = pil_image.resize(new_size, Image.Resampling.LANCZOS)
                    
                    ctk_img = ctk.CTkImage(light_image=pil_image, size=pil_image.size)
                    self.after(0, lambda img=ctk_img: self.update_ui(video_frame=img))
                    
                    # Also update progress bar and status, but less frequently to reduce calls
                    if frame_count % 10 == 0:
                        progress = (frame_count + 1) / total_frames
                        self.after(0, lambda p=progress: self.update_ui(progress=p))
                    
                    time.sleep(1/60) # Control playback speed

            # self.generate_summary_and_graph() # Can be re-enabled later

        except Exception as e:
            print(f"Error during processing: {e}")
        finally:
            self.processing_active = False
            self.select_button.configure(state="normal")
            if 'cap' in locals(): cap.release()
            print("Processing finished.")

    def generate_summary_and_graph(self):
        # (This function is unchanged but can be used later)
        pass
        
if __name__ == "__main__":
    app = DanceApp()
    app.mainloop()