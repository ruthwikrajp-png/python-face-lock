import cv2
import os
import time

# -----------------------------
# SETTINGS
# -----------------------------

SAMPLES_PER_DIRECTION = 50

directions = [
    ("front", "LOOK STRAIGHT"),
    ("right", "SLOWLY TURN RIGHT"),
    ("left", "SLOWLY TURN LEFT"),
    ("up", "SLOWLY LOOK UP"),
    ("down", "SLOWLY LOOK DOWN"),
    ("natural", "MOVE YOUR HEAD NATURALLY")
]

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
# CREATE DATASET FOLDERS
# -----------------------------

os.makedirs("dataset", exist_ok=True)

for folder, _ in directions:
    os.makedirs(f"dataset/{folder}", exist_ok=True)

# -----------------------------
# MAIN REGISTRATION
# -----------------------------

for direction, instruction in directions:

    print()
    print("==============================")
    print(instruction)
    print("==============================")

    # Countdown
    for seconds in range(3, 0, -1):

        start = time.time()

        while time.time() - start < 1:

            success, frame = camera.read()

            if not success:
                continue

            cv2.putText(
                frame,
                instruction,
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Starting in {seconds}",
                (30, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.imshow("Face Registration", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                camera.release()
                cv2.destroyAllWindows()
                exit()

    count = 0

    while count < SAMPLES_PER_DIRECTION:

        success, frame = camera.read()

        if not success:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(100, 100)
        )

        # Only capture when exactly one face is visible
        if len(faces) == 1:

            x, y, w, h = faces[0]

            face = gray[y:y+h, x:x+w]

            count += 1

            filename = (
                f"dataset/{direction}/"
                f"{count:03d}.jpg"
            )

            cv2.imwrite(filename, face)

            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                (0, 255, 0),
                2
            )

        # -----------------------------
        # DISPLAY
        # -----------------------------

        cv2.putText(
            frame,
            instruction,
            (30, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Samples: {count}/{SAMPLES_PER_DIRECTION}",
            (30, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow("Face Registration", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            camera.release()
            cv2.destroyAllWindows()
            exit()

    print(f"{direction.upper()} completed!")

camera.release()
cv2.destroyAllWindows()

print()
print("==============================")
print("FACE REGISTRATION COMPLETED")
print("==============================")
print("300 face samples captured.")
