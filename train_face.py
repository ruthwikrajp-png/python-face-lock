import cv2
import os
import numpy as np

DATASET_PATH = "dataset"
MODEL_PATH = "face_model.yml"

recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
labels = []

total_images = 0

print("Loading face dataset...")

# Go through every direction folder
for direction in os.listdir(DATASET_PATH):

    direction_path = os.path.join(
        DATASET_PATH,
        direction
    )

    if not os.path.isdir(direction_path):
        continue

    print(f"Loading: {direction}")

    for filename in os.listdir(direction_path):

        if not filename.lower().endswith(".jpg"):
            continue

        image_path = os.path.join(
            direction_path,
            filename
        )

        image = cv2.imread(
            image_path,
            cv2.IMREAD_GRAYSCALE
        )

        if image is None:
            continue

        faces.append(image)

        # 1 = Ruthwik
        labels.append(1)

        total_images += 1

print()
print(f"Total images loaded: {total_images}")

if total_images == 0:
    print("No training images found!")
    exit()

print("Training recognizer...")

recognizer.train(
    faces,
    np.array(labels)
)

recognizer.write(MODEL_PATH)

print()
print("==============================")
print("TRAINING COMPLETED")
print("==============================")
print(f"Images used: {total_images}")
print(f"Model saved: {MODEL_PATH}")