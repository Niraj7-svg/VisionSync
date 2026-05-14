import face_recognition
import os
import json
import time
import tempfile
from datetime import datetime

class FaceDatabase:
    def __init__(self, faces_dir="known_faces", log_dir="logs"):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.faces_dir = os.path.join(self.base_dir, faces_dir)
        self.log_folder = os.path.join(self.base_dir, log_dir)
        
        self.known_names = []
        self.known_faces = []
        self.last_seen = {} 
        
        if not os.path.exists(self.log_folder):
            os.makedirs(self.log_folder)
            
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