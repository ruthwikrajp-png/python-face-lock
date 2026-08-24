import cv2
import mediapipe as mp
import math
import time

# =====================================================
# SETTINGS
# =====================================================

RECOGNITION_THRESHOLD = 50.5
REQUIRED_MATCHES = 5
REQUIRED_BLINKS = 1

# =====================================================
# CAMERA
# =====================================================

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Could not open camera")
    exit()

# =====================================================
# FACE DETECTOR
# =====================================================

face_detector = cv2.CascadeClassifier(
    "haarcascade_frontalface_default.xml"
)

if face_detector.empty():
    print("Could not load face detector")
    exit()

# =====================================================
# FACE RECOGNIZER
# =====================================================

recognizer = cv2.face.LBPHFaceRecognizer_create()

recognizer.read("face_model.yml")

# =====================================================
# MEDIAPIPE
# =====================================================

BaseOptions = mp.tasks.BaseOptions

FaceLandmarker = (
    mp.tasks.vision.FaceLandmarker
)

FaceLandmarkerOptions = (
    mp.tasks.vision.FaceLandmarkerOptions
)

VisionRunningMode = (
    mp.tasks.vision.RunningMode
)

options = FaceLandmarkerOptions(

    base_options=BaseOptions(
        model_asset_path="face_landmarker.task"
    ),

    running_mode=VisionRunningMode.IMAGE,

    num_faces=1,

    min_face_detection_confidence=0.5,

    min_face_presence_confidence=0.5,

    min_tracking_confidence=0.5
)

landmarker = (
    FaceLandmarker.create_from_options(options)
)

# =====================================================
# EYE LANDMARKS
# =====================================================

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


def eye_aspect_ratio(
    landmarks,
    eye
):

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
        2.0 * horizontal
    )


# =====================================================
# STATE
# =====================================================

match_count = 0

blink_count = 0

eye_closed = False

verified = False

status = "WAITING"

# =====================================================
# MAIN LOOP
# =====================================================

while True:

    success, frame = camera.read()

    if not success:
        print("Camera error")
        break

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    # -------------------------------------------------
    # FACE DETECTION
    # -------------------------------------------------

    faces = face_detector.detectMultiScale(
        gray,

        scaleFactor=1.1,

        minNeighbors=5,

        minSize=(100, 100)
    )

    if len(faces) == 1:

        x, y, w, h = faces[0]

        face = gray[
            y:y+h,
            x:x+w
        ]

        # -------------------------------------------------
        # FACE RECOGNITION
        # -------------------------------------------------

        label, distance_value = (
            recognizer.predict(face)
        )

        if distance_value <= RECOGNITION_THRESHOLD:

            match_count += 1

        else:

            match_count = 0

            blink_count = 0

            verified = False

        # -------------------------------------------------
        # LIVENESS
        # -------------------------------------------------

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

            landmarks = (
                result.face_landmarks[0]
            )

            left_ratio = (
                eye_aspect_ratio(
                    landmarks,
                    LEFT_EYE
                )
            )

            right_ratio = (
                eye_aspect_ratio(
                    landmarks,
                    RIGHT_EYE
                )
            )

            eye_ratio = (
                left_ratio +
                right_ratio
            ) / 2

            # Eye closed

            if eye_ratio < 0.20:

                eye_closed = True

            # Eye opened again

            else:

                if eye_closed:

                    blink_count += 1

                    eye_closed = False

        # -------------------------------------------------
        # VERIFY
        # -------------------------------------------------

        if (
            match_count >= REQUIRED_MATCHES
            and blink_count >= REQUIRED_BLINKS
        ):

            verified = True

            status = "RUTHWIK VERIFIED"

        elif match_count >= REQUIRED_MATCHES:

            status = "BLINK TO VERIFY"

        else:

            status = "IDENTIFYING..."

        # -------------------------------------------------
        # DRAW
        # -------------------------------------------------

        if verified:

            rectangle_color = (
                0,
                255,
                0
            )

        else:

            rectangle_color = (
                0,
                255,
                255
            )

        cv2.rectangle(

            frame,

            (x, y),

            (x+w, y+h),

            rectangle_color,

            2
        )

        cv2.putText(

            frame,

            status,

            (x, y - 40),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.7,

            rectangle_color,

            2
        )

        cv2.putText(

            frame,

            f"Distance: {distance_value:.1f}",

            (x, y - 10),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.6,

            rectangle_color,

            2
        )

        cv2.putText(

            frame,

            f"Blinks: {blink_count}",

            (20, 40),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.8,

            (255, 255, 255),

            2
        )

    else:

        status = "NO FACE"

        match_count = 0

        blink_count = 0

        verified = False

    # =================================================
    # WINDOW
    # =================================================

    cv2.putText(

        frame,

        "FACE LOCK",

        (20, 80),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.8,

        (0, 255, 255),

        2
    )

    cv2.imshow(

        "Face Lock",

        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


# =====================================================
# CLEANUP
# =====================================================

camera.release()

cv2.destroyAllWindows()

landmarker.close()