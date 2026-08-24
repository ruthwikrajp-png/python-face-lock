import cv2
import time

# -----------------------------
# SETTINGS
# -----------------------------

THRESHOLD = 50.5

REQUIRED_MATCHES = 5
REQUIRED_UNKNOWN = 8

# -----------------------------
# CAMERA
# -----------------------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Could not open camera")
    exit()

# -----------------------------
# FACE DETECTOR
# -----------------------------

face_detector = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

if face_detector.empty():
    print("Could not load face detector")
    exit()

# -----------------------------
# RECOGNIZER
# -----------------------------

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("face_model.yml")

# -----------------------------
# STATE
# -----------------------------

match_count = 0
unknown_count = 0

status = "WAITING"

# -----------------------------
# MAIN LOOP
# -----------------------------

while True:

    success, frame = camera.read()

    if not success:
        print("Could not access camera")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    if len(faces) == 0:

        status = "NO FACE"

        match_count = 0
        unknown_count = 0

    elif len(faces) == 1:

        x, y, w, h = faces[0]

        face = gray[y:y+h, x:x+w]

        label, distance = recognizer.predict(face)

        # -----------------------------
        # RECOGNITION
        # -----------------------------

        if distance <= THRESHOLD:

            match_count += 1
            unknown_count = 0

            if match_count >= REQUIRED_MATCHES:
                status = "RUTHWIK VERIFIED"

        else:

            unknown_count += 1
            match_count = 0

            if unknown_count >= REQUIRED_UNKNOWN:
                status = "UNKNOWN"

        # -----------------------------
        # DRAW FACE
        # -----------------------------

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Distance: {distance:.1f}",
            (x, y - 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            status,
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    else:

        status = "MULTIPLE FACES"

        match_count = 0
        unknown_count = 0

    # -----------------------------
    # DISPLAY
    # -----------------------------

    cv2.putText(
        frame,
        "FACE LOCK PROTOTYPE",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Status: {status}",
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    cv2.imshow("Face Lock", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()