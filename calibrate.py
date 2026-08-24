import cv2
import statistics

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Could not open camera")
    exit()

face_detector = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("face_model.yml")

values = []

print("CALIBRATION STARTED")
print("Look at the camera and slowly move your head.")
print("Collecting 100 valid measurements...")
print("Press Q to cancel.")

while len(values) < 100:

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

    if len(faces) == 1:

        x, y, w, h = faces[0]

        face = gray[y:y+h, x:x+w]

        label, distance = recognizer.predict(face)

        values.append(distance)

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )

    cv2.putText(
        frame,
        f"Measurements: {len(values)}/100",
        (30, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    cv2.imshow("Face Calibration", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

if len(values) < 20:
    print("Not enough measurements.")
    exit()

mean_value = statistics.mean(values)
median_value = statistics.median(values)
maximum_value = max(values)

# Safety margin
threshold = median_value * 1.6

# Don't allow an extremely high threshold
threshold = min(threshold, 60)

print()
print("==============================")
print("CALIBRATION COMPLETE")
print("==============================")
print(f"Average distance : {mean_value:.2f}")
print(f"Median distance  : {median_value:.2f}")
print(f"Maximum distance : {maximum_value:.2f}")
print(f"Recommended threshold: {threshold:.2f}")
print("==============================")