import cv2
import mediapipe as mp
import math

# -----------------------------
# CAMERA
# -----------------------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Could not open camera")
    exit()

# -----------------------------
# MEDIAPIPE
# -----------------------------

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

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

landmarker = FaceLandmarker.create_from_options(options)

# -----------------------------
# EYE LANDMARKS
# -----------------------------

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]


def distance(p1, p2):

    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


def eye_aspect_ratio(landmarks, eye):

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

    return (vertical1 + vertical2) / (
        2.0 * horizontal
    )


blink_count = 0
eye_closed = False

# -----------------------------
# MAIN LOOP
# -----------------------------

while True:

    success, frame = camera.read()

    if not success:
        break

    frame_rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=frame_rgb
    )

    result = landmarker.detect(mp_image)

    status = "LOOKING FOR FACE"

    if result.face_landmarks:

        landmarks = result.face_landmarks[0]

        left_ratio = eye_aspect_ratio(
            landmarks,
            LEFT_EYE
        )

        right_ratio = eye_aspect_ratio(
            landmarks,
            RIGHT_EYE
        )

        eye_ratio = (
            left_ratio + right_ratio
        ) / 2

        # Eye closed
        if eye_ratio < 0.20:

            eye_closed = True

        # Eye opened
        else:

            if eye_closed:

                blink_count += 1
                eye_closed = False

        if blink_count >= 1:

            status = "LIVE FACE DETECTED"

        else:

            status = "BLINK ONCE"

        cv2.putText(
            frame,
            f"Blinks: {blink_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

    cv2.putText(
        frame,
        status,
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow(
        "Liveness Test",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
landmarker.close()