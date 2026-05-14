
```markdown
VisionSync

A high-performance, real-time biometric attendance and security logging system. Built with a synchronous Python/Flask computer vision backend and a Next.js frontend dashboard.

## ⚙️ Core Architecture
* **AI Engine:** `dlib` & `face_recognition` (C++ bindings)
* **Computer Vision:** OpenCV (`cv2`)
* **Backend:** Python 3.11, Flask, REST API
* **Frontend:** Next.js, Tailwind CSS, React
* **Tracking:** Spatial Centroid Tracking (prevents bounding box identity-theft)
* **Security Threshold:** `0.48` Euclidean distance tolerance
* **Threat Mitigation:** Dynamic Threat Memory (Tracks unregistered faces in RAM, enforces a 10-minute capture cooldown, and logs compressed 720p snapshots).

---

## 🛠 Prerequisites (Multi-Platform)

Because the underlying facial recognition AI (`dlib`) is a C++ machine learning toolkit, your operating system must have C++ build tools installed before Python can compile the dependencies.

### 1. OS-Specific C++ Compilers
* **Windows:** Install [Visual Studio C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/). Ensure "Desktop development with C++" is checked during installation.
* **macOS:** Install Homebrew, then run:
  `brew install cmake`
* **Linux (Ubuntu/Debian):**
  `sudo apt-get update`
  `sudo apt-get install build-essential cmake`

### 2. Base Software
* **Python 3.9 - 3.11** (Highly recommended to ensure pre-built wheel compatibility. Python 3.12+ may encounter build failures).
* **Node.js** (v18+ recommended for Next.js).

---

## 🚀 Backend Setup & Installation

1. **Initialize the Virtual Environment:**
   Navigate to the root directory and create your isolated environment.
   `python -m venv .venv`
   * Activate on Windows: `.venv\Scripts\activate`
   * Activate on Mac/Linux: `source .venv/bin/activate`

2. **The Machine Learning Pipeline:**
   Install the AI engine. *Note: Depending on your OS, `dlib` may take several minutes to compile.*
   `pip install "setuptools<70.0.0"`
   `pip install cmake`
   `pip install dlib`
   `pip install face_recognition`
   *(Crucial: The setuptools downgrade is strongly recommended for Python 3.11+ environments, which lack the legacy `pkg_resources` module required to load the heavy AI weights).*

3. **Install the Web Framework & Vision Libraries:**
   `pip install opencv-python flask flask-cors numpy`

4. **Boot the Backend Server:**
   `python app.py`
   *The Flask API and camera feed will initialize on `http://127.0.0.1:5001`*

---

## 🖥 Frontend Setup & Installation

The UI is nested within the `trace-m-ui` directory.

1. **Navigate to the frontend folder:**
   `cd trace-m-ui`

2. **Install Node Dependencies:**
   `npm install`

3. **Boot the Dashboard:**
   `npm run dev`
   *The Next.js application will launch on `http://localhost:3000`*

---

## 📁 Data Structure
* `/known_faces/`: Drop high-resolution `.jpg` portraits here to register authorized users. The filename becomes the person's identity (e.g., `Niraj.jpg`). Provide multiple angles for better accuracy.
* `/logs/`: Contains the daily JSON attendance ledgers.
* `/static/unknown_captures/`: Contains the compressed 720p snapshots of unauthorized individuals, automatically organized by date.

```