import cv2
import face_recognition
import numpy as np

class VisionEngine:
    def __init__(self, database, tolerance=0.48):
        self.db = database
        self.tolerance = tolerance
        self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            print("System: [!] Critical Error - Cannot connect to camera hardware.")

    def __del__(self):
        if self.camera.isOpened():
            self.camera.release()

    def process_frame(self, frame):
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Save a clean copy of the frame for the security capture
        clean_capture_frame = frame.copy()
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        for encoding, location in zip(face_encodings, face_locations):
            top, right, bottom, left = location
            name = "Unknown"
            
            face_distances = face_recognition.face_distance(self.db.known_faces, encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                score = face_distances[best_match_index]
                
                if score < self.tolerance:
                    name = self.db.known_names[best_match_index]
                    if self.db.should_log(name, cooldown_seconds=600):
                        self.db.log_attendance(name)
                else:
                    # Target missed the threshold. Process as unauthorized.
                    name = self.db.process_unknown(encoding, clean_capture_frame, self.tolerance)
            else:
                # No database exists at all. Process as unauthorized.
                name = self.db.process_unknown(encoding, clean_capture_frame, self.tolerance)
                        
            top *= 4; right *= 4; bottom *= 4; left *= 4
            
            color = (0, 255, 0) if "Unknown" not in name else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
        return frame

    def generate_stream(self):
        while True:
            success, frame = self.camera.read()
            if not success:
                break
                
            processed_frame = self.process_frame(frame)
            ret, buffer = cv2.imencode('.jpg', processed_frame)
            
            yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')