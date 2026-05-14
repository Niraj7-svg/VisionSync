import os
import json
from datetime import datetime
from flask import Flask, render_template, Response, request, jsonify
from flask_cors import CORS

from database import FaceDatabase
from vision import VisionEngine

class AttendanceServer:
    def __init__(self, host='0.0.0.0', port=5001):
        self.host = host
        self.port = port
        
        # Instantiate core objects
        self.db = FaceDatabase()
        self.vision_engine = VisionEngine(self.db, tolerance=0.48)
        
        # Configure Web Framework
        base_dir = os.path.abspath(os.path.dirname(__file__))
        template_dir = os.path.join(base_dir, 'templates')
        self.app = Flask(__name__, template_folder=template_dir)
        CORS(self.app)
        
        self._register_routes()

    def _register_routes(self):
        @self.app.route('/')
        def index():
            return render_template('index.html')

        @self.app.route('/video_feed')
        def video_feed():
            return Response(
                self.vision_engine.generate_stream(), 
                mimetype='multipart/x-mixed-replace; boundary=frame'
            )

        @self.app.route('/api/ledger')
        def api_ledger():
            target_date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
            log_path = self.db.get_log_path(target_date)
            
            if not os.path.exists(log_path): 
                return jsonify([])
                
            try:
                with open(log_path, 'r') as f: 
                    data = json.load(f)
                data.sort(key=lambda x: x['timestamp'], reverse=True)
                return jsonify(data)
            except Exception as e: 
                return jsonify({"error": str(e)}), 500

    def run(self):
        print(f"System: [Server] Booting Trace-M API on {self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, debug=False)

if __name__ == "__main__":
    server = AttendanceServer()
    server.run()