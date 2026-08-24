import cv2
import mediapipe as mp
import math
import time
import ctypes

# ==========================================
# SETTINGS
# ==========================================

THRESHOLD = 50.5

REQUIRED_MATCHES = 5
REQUIRED_BLINKS = 1

ABSENCE_TIMEOUT = 45


# ==========================================
# CAMERA
# ==========================================

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Could not open camera")
    exit()


# ==========================================
# FACE DETECTOR
# ==========================================

face_detector = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

if face_detector.empty():
    print("Could not load face detector")
    exit()


# ==========================================
# FACE RECOGNIZER
# ==========================================

recognizer = cv2.face.LBPHFaceRecognizer_create()

recognizer.read("face_model.yml")


# ==========================================
# MEDIAPIPE
# ==========================================

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


options = FaceLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path="face_landmarker.task"
    ),
    running_mode=VisionRunningMode.IMAGE,
    num_faces=1
)


landmarker = FaceLandmarker.create_from_options(
    options
)


# ==========================================
# EYE LANDMARKS
# ==========================================

LEFT_EYE = [
    362,
    385,
    387,
    263,
    373,
    380
]

RIGHT_EYE = [
    33,
    160,
    158,
    133,
    153,
    144
]


def distance(p1, p2):

    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


def eye_ratio(landmarks, eye):

    vertical1 = distance(
        landmarks[eye[1]],
        landmarks[eye[5]]
    )

    vertical2 = distance(
        landmarks[eye[2]],
        landmarks[eye[4]]
    )

    horizontal = distance(
        landmarks[eye[0]],
        landmarks[eye[3]]
    )

    return (
        vertical1 + vertical2
    ) / (
        2 * horizontal
    )


# ==========================================
# STATE
# ==========================================

match_count = 0

blink_count = 0

eye_closed = False

verified = False

absence_start = None

windows_locked = False


# ==========================================
# MAIN LOOP
# ==========================================

while True:

    success, frame = camera.read()

    if not success:

        print("Camera frame error")
        break


    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )


    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )


    # ======================================
    # EXACTLY ONE FACE
    # ======================================

    if len(faces) == 1:

        x, y, w, h = faces[0]

        face = gray[
            y:y+h,
            x:x+w
        ]


        # ==================================
        # FACE RECOGNITION
        # ==================================

        label, distance_value = (
            recognizer.predict(face)
        )


        if distance_value <= THRESHOLD:

            match_count += 1

        else:

            match_count = 0

            blink_count = 0

            verified = False


        # ==================================
        # LIVENESS
        # ==================================

        frame_rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )


        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=frame_rgb
        )


        result = landmarker.detect(
            mp_image
        )


        if result.face_landmarks:

            landmarks = result.face_landmarks[0]


            left = eye_ratio(
                landmarks,
                LEFT_EYE
            )


            right = eye_ratio(
                landmarks,
                RIGHT_EYE
            )


            eyes = (
                left + right
            ) / 2


            if eyes < 0.20:

                eye_closed = True


            elif eye_closed:

                blink_count += 1

                eye_closed = False


        # ==================================
        # VERIFICATION
        # ==================================

        if (
            match_count >= REQUIRED_MATCHES
            and blink_count >= REQUIRED_BLINKS
        ):

            verified = True


        # ==================================
        # USER PRESENT
        # ==================================

        if verified:

            absence_start = None

            status = "RUTHWIK PRESENT"

        elif match_count >= REQUIRED_MATCHES:

            status = "BLINK TO VERIFY"

        else:

            status = "IDENTIFYING"


        # ==================================
        # DRAW
        # ==================================

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )


        cv2.putText(
            frame,
            status,
            (x, y - 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )


        cv2.putText(
            frame,
            f"Distance: {distance_value:.1f}",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )


        cv2.putText(
            frame,
            f"Blinks: {blink_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )


    # ======================================
    # NO FACE / MULTIPLE FACES
    # ======================================

    else:

        match_count = 0

        blink_count = 0

        verified = False


        if absence_start is None:

            absence_start = time.time()


        elapsed = (
            time.time()
            - absence_start
        )


        remaining = max(
            0,
            ABSENCE_TIMEOUT
            - int(elapsed)
        )


        status = "FACE NOT DETECTED"


        # ==================================
        # REAL WINDOWS LOCK
        # ==================================

        if (
            elapsed >= ABSENCE_TIMEOUT
            and not windows_locked
        ):

            windows_locked = True

            print(
                "Face absent for 10 seconds."
            )

            print(
                "Locking Windows..."
            )


            camera.release()

            cv2.destroyAllWindows()

            landmarker.close()


            ctypes.windll.user32.LockWorkStation()

            break


        cv2.putText(
            frame,
            f"Lock in: {remaining}s",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )


    # ======================================
    # HEADER
    # ======================================

    cv2.putText(
        frame,
        "REAL FACE LOCK | Q = EXIT",
        (20, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )


    # ======================================
    # SHOW WINDOW
    # ======================================

    cv2.imshow(
        "Face Lock",
        frame
    )


    # ======================================
    # SAFE EXIT
    # ======================================

    if cv2.waitKey(1) & 0xFF == ord("q"):

        print(
            "Face lock stopped safely."
        )

        break


# ==========================================
# CLEANUP
# ==========================================

camera.release()

cv2.destroyAllWindows()

try:
    landmarker.close()
except:
    pass

print("Program ended.")