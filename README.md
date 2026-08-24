# 🔐 Python Face Recognition Auto-Lock

A Python-based face recognition and liveness detection system that uses a webcam to recognize an enrolled user and automatically lock Windows when the user leaves the camera view.

> ⚠️ This is an experimental computer-vision project. It is NOT a replacement for Windows Hello Face and cannot bypass Windows authentication or automatically unlock Windows.

---

## 📌 Project Overview

This project was built to explore how face recognition, liveness detection, and operating-system automation can be combined into a practical security application.

The system continuously monitors the webcam and:

1. Detects a face.
2. Recognizes the enrolled user.
3. Performs a blink-based liveness check.
4. Determines whether the user is present.
5. Starts an absence countdown when the user leaves.
6. Locks Windows automatically after the configured timeout.

---

## ✨ Features

- 📷 Real-time webcam monitoring
- 👤 Face detection using OpenCV
- 🧠 LBPH-based face recognition
- 📸 Face enrollment and training
- 👁️ Blink-based liveness detection
- 📊 Face-recognition calibration
- ⏱️ Configurable absence timeout
- 🔒 Windows automatic locking
- 🛑 Safe camera shutdown
- ⌨️ Emergency `Q` exit during development
- 🪟 Windows startup/task scheduling support

---

## 🏗️ System Architecture

```text
                    ┌───────────────┐
                    │    Webcam     │
                    └───────┬───────┘
                            │
                            ▼
                 ┌────────────────────┐
                 │  Face Detection     │
                 │      OpenCV         │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Face Recognition   │
                 │       LBPH         │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │ Liveness Detection │
                 │   Blink Detection  │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │  User Verified?    │
                 └─────────┬──────────┘
                           │
                 ┌─────────┴─────────┐
                 │                   │
                YES                  NO
                 │                   │
                 ▼                   ▼
          User Present        Start Absence Timer
                                     │
                                     ▼
                              Timeout Reached
                                     │
                                     ▼
                          ┌─────────────────────┐
                          │ Windows Lock API    │
                          │   LockWorkStation() │
                          └─────────────────────┘

🧰 Technologies Used
Technology	Purpose
Python	Main programming language
OpenCV	Computer vision and face detection
LBPH	Face recognition
MediaPipe	Facial landmarks and liveness detection
NumPy	Numerical processing
Windows API	Locking the Windows workstation
Git	Version control
GitHub	Source-code hosting

📂 Project Structure
python-face-lock/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── face_lock.py
├── face_lock_final.py
├── safe_face_lock.py
│
├── capture_face.py
├── train_face.py
├── recognize_face.py
├── liveness_test.py
├── calibrate.py
│
├── safe_camera_test.py
├── windows_lock_test.py
├── lock_screen.py
│
└── haarcascade_frontalface_default.xml


⚙️ Installation
1. Clone the repository
git clone YOUR_REPOSITORY_URL
cd python-face-lock
2. Install dependencies
pip install -r requirements.txt
3. Verify OpenCV
python -c "import cv2; print(cv2.__version__)"


📸 Face Enrollment

The system requires training images of the authorized user.

Run:

python capture_face.py

Capture multiple images from different:

Angles
Distances
Head positions
Lighting conditions


🧠 Training

After collecting the images:

python train_face.py

This generates the trained recognition model locally.

Privacy

Face images and trained biometric models should not be uploaded to GitHub.

The repository's .gitignore excludes:

face_data/
*.jpg
*.jpeg
*.png
*.yml
*.yaml


👁️ Liveness Detection

The project uses facial landmarks to detect eye movement and blinking.

The purpose is to make the system harder to fool with a static photograph.

The liveness test can be run with:

python liveness_test.py


🚀 Running the Application

Run:

python face_lock.py

The application will:

Start camera
     ↓
Detect face
     ↓
Recognize user
     ↓
Perform liveness check
     ↓
Monitor presence
     ↓
User leaves
     ↓
Absence timeout
     ↓
Lock Windows


⚠️ Limitations

This project is intended for educational and experimental purposes.

It is not a production authentication system.

Current limitations
LBPH recognition can be sensitive to lighting.
Recognition accuracy can decrease with extreme head angles.
Standard webcams may not provide strong anti-spoofing capabilities.
Blink detection is basic liveness detection.
Recognition performance depends on the training dataset.
The system does not provide hardware-backed biometric authentication.
The system does not integrate with Windows Hello.
The Python program cannot bypass Windows authentication.
Automatic Windows unlocking is not supported.

🧩 Development Journey

The project was developed incrementally.

Camera Testing
      ↓
Face Detection
      ↓
Face Collection
      ↓
Face Training
      ↓
Face Recognition
      ↓
Multi-angle Training
      ↓
Recognition Calibration
      ↓
Liveness Detection
      ↓
Safe Face Lock
      ↓
Windows Lock Integration
      ↓
Startup Automation
      ↓
GitHub Project

This incremental approach helped isolate hardware, computer-vision, recognition, and Windows integration issues instead of trying to build everything at once.

👨‍💻 Author
Ruthwik Raj

Computer Science student interested in:

Software Development
Computer Vision
Artificial Intelligence
System Programming
Problem Solving

This project was built as a hands-on exploration of computer vision and operating-system automation.

📄 License

This project is intended primarily for educational and experimental use.

If you reuse or modify the project, please provide appropriate attribution.

⭐ Project Status

Status: Completed prototype


Run these three commands in the VS Code terminal:

```powershell
git add README.md
git commit -m "Add comprehensive project documentation"
git push
