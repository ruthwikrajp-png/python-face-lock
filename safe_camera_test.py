import cv2

print("Starting camera test...")

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("❌ Camera could not be opened")
    input("Press Enter to exit...")
    exit()

print("✅ Camera opened")
print("Press Q to close the camera window.")

while True:

    success, frame = camera.read()

    if not success:
        print("❌ Could not read camera frame")
        break

    cv2.putText(
        frame,
        "CAMERA TEST - Press Q to exit",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("Safe Camera Test", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Camera closed safely.")