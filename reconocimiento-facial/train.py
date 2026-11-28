"""
train.py — Entrenamiento LBPH.
Conserva las etiquetas originales de los tutores.
"""

import os
import json
import cv2
import numpy as np

cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_PATH = os.path.join(BASE_DIR, "models", "lbph_model.yml")
LABELS_PATH = os.path.join(BASE_DIR, "models", "labels.json")


def load_dataset():

    faces = []
    labels = []
    label_map = {}

    for carpeta in sorted(os.listdir(DATASET_DIR)):

        carpeta_path = os.path.join(DATASET_DIR, carpeta)

        if not os.path.isdir(carpeta_path):
            continue

        try:
            label = int(carpeta.split("_", 1)[0])

        except ValueError:
            print(f"Carpeta ignorada: {carpeta}")
            continue

        if label in label_map:
            raise ValueError(f"Etiqueta duplicada: {label}")

        imagenes = []

        for fname in sorted(os.listdir(carpeta_path)):

            img_path = os.path.join(carpeta_path, fname)

            img = cv2.imread(
                img_path,
                cv2.IMREAD_GRAYSCALE
            )

            if img is None:
                continue

            if img.shape != (200, 200):
                img = cv2.resize(img, (200, 200))

            imagenes.append(img)

        if not imagenes:
            continue

        label_map[label] = carpeta

        faces.extend(imagenes)
        labels.extend([label] * len(imagenes))

    return faces, np.array(labels, dtype=np.int32), label_map


if __name__ == "__main__":

    os.makedirs(
        os.path.join(BASE_DIR, "models"),
        exist_ok=True
    )

    faces, labels, label_map = load_dataset()

    if not faces:
        raise SystemExit("No hay rostros en dataset/.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    recognizer.train(faces, labels)

    recognizer.write(MODEL_PATH)

    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        json.dump(
            label_map,
            f,
            ensure_ascii=False,
            indent=4
        )

    print("Entrenamiento completado correctamente.")
    print(f"Fotografias: {len(faces)}")
    print(f"Tutores: {len(label_map)}")
    print(f"Etiquetas: {label_map}")
    print(f"Modelo guardado en: {MODEL_PATH}")