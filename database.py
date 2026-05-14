import face_recognition
import os
import json
import time
import tempfile
import cv2
import numpy as np
from datetime import datetime

class FaceDatabase:
    def __init__(self, faces_dir="known_faces", log_dir="logs"):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.faces_dir = os.path.join(self.base_dir, faces_dir)
        self.log_folder = os.path.join(self.base_dir, log_dir)
        
        # Static directory for serving compressed images to Next.js
        self.static_dir = os.path.join(self.base_dir, "static")
        self.unknown_captures_dir = os.path.join(self.static_dir, "unknown_captures")
        
        self.known_names = []
        self.known_faces = []
        self.last_seen = {} 
        
        # Threat Memory: Holds unknowns in RAM to enforce the 10-minute cooldown
        self.session_unknowns = [] 
        
        for folder in [self.log_folder, self.static_dir, self.unknown_captures_dir]:
            if not os.path.exists(folder):
                os.makedirs(folder)
            
        self._preload_identities()

    def _preload_identities(self):
        print("System: [Database] Compiling 128-d dlib embeddings...")
        if not os.path.exists(self.faces_dir):
            os.makedirs(self.faces_dir)
            return

        files = [f for f in os.listdir(self.faces_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        for filename in files:
            path = os.path.join(self.faces_dir, filename)
            try:
                image = face_recognition.load_image_file(path)
                encodings = face_recognition.face_encodings(image)
                if encodings:
                    self.known_faces.append(encodings[0])
                    self.known_names.append(os.path.splitext(filename)[0])
                    print(f"System: [Database] Verified -> {os.path.splitext(filename)[0]}")
            except Exception as e:
                print(f"System: [Database] Error on {filename}: {e}")

    def get_log_path(self, date_str=None):
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.log_folder, f"{date_str}.json")

    def should_log(self, name, cooldown_seconds=600):
        current_time = time.time()
        log_path = self.get_log_path()

        if name in self.last_seen:
            if (current_time - self.last_seen[name]) < cooldown_seconds:
                return False

        if os.path.exists(log_path):
            try:
                with open(log_path, 'r') as f:
                    data = json.load(f)
                    records = [r for r in data if r['name'] == name]
                    if records:
                        last_ts = datetime.strptime(records[-1]['timestamp'], "%Y-%m-%d %H:%M:%S")
                        if (current_time - time.mktime(last_ts.timetuple())) < cooldown_seconds:
                            self.last_seen[name] = time.mktime(last_ts.timetuple())
                            return False
            except: 
                pass
        return True

    def log_attendance(self, name):
        now = datetime.now()
        log_path = self.get_log_path(now.strftime("%Y-%m-%d"))
        entry = {
            "name": name, 
            "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"), 
            "date": now.strftime("%Y-%m-%d")
        }
        
        data = []
        if os.path.exists(log_path):
            try:
                with open(log_path, 'r') as f: 
                    data = json.load(f)
            except: 
                data = []

        data.append(entry)

        fd, temp_path = tempfile.mkstemp(dir=self.log_folder, text=True)
        with os.fdopen(fd, 'w') as f:
            json.dump(data, f, indent=4)
        os.replace(temp_path, log_path)
        
        self.last_seen[name] = time.time()
        print(f"System: [Ledger] Logged {name} successfully.")

    def _get_next_unknown_id(self, target_date):
        daily_dir = os.path.join(self.unknown_captures_dir, target_date)
        if not os.path.exists(daily_dir):
            return 1
        files = [f for f in os.listdir(daily_dir) if f.startswith("Unknown_")]
        if not files:
            return 1
            
        max_id = 0
        for f in files:
            try:
                num = int(f.split('_')[1])
                if num > max_id:
                    max_id = num
            except:
                pass
        return max_id + 1

    def process_unknown(self, encoding, clean_frame, tolerance):
        current_time = time.time()
        uid = None
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        
        # Check if this stranger is already in our session memory
        if self.session_unknowns:
            known_unknown_encodings = [u["encoding"] for u in self.session_unknowns]
            distances = face_recognition.face_distance(known_unknown_encodings, encoding)
            if len(distances) > 0:
                best_match = np.argmin(distances)
                if distances[best_match] < tolerance:
                    uid = self.session_unknowns[best_match]["id"]
                    
                    # Enforce 10-Minute Cooldown
                    if (current_time - self.session_unknowns[best_match]["last_seen"]) < 600:
                        return uid
                        
                    # If 10 minutes have passed, update time and capture again
                    self.session_unknowns[best_match]["last_seen"] = current_time

        # Generate a new ID if they are completely unrecognized
        if not uid:
            next_id = self._get_next_unknown_id(date_str)
            uid = f"Unknown_{str(next_id).zfill(3)}"
            self.session_unknowns.append({"id": uid, "encoding": encoding, "last_seen": current_time})

        # Image Compression & Storage
        time_str = now.strftime("%H-%M-%S")
        daily_dir = os.path.join(self.unknown_captures_dir, date_str)
        if not os.path.exists(daily_dir):
            os.makedirs(daily_dir)
            
        filepath = os.path.join(daily_dir, f"{uid}_{time_str}.jpg")
        
        height, width = clean_frame.shape[:2]
        scale = 720 / float(max(height, 1))
        new_width = int(width * scale)
        resized_frame = cv2.resize(clean_frame, (new_width, 720))
        
        # Compress at 50% quality to save storage
        cv2.imwrite(filepath, resized_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])
        print(f"System: [Security] Unauthorized presence captured -> {uid}")
        
        return uid