"""
enroll.py — Registro facial de tutores mediante Haar Cascade.
Utilizado por registrar_web.py.
"""

import os
import cv2

from detector import detectar_rostros, recortar_rostro_gris

DATASET_DIR = "dataset"


def save_face(frame_bgr, out_dir, count):

    rostros = detectar_rostros(frame_bgr)

    # Solo capturar cuando existe un rostro.
    if len(rostros) != 1:
        return count

    # Recortar el rostro en escala de grises.
    face_crop = recortar_rostro_gris(
        frame_bgr,
        rostros[0]
    )

    # Crear la carpeta si no existe.
    os.makedirs(out_dir, exist_ok=True)

    # Ruta de la fotografía.
    filepath = os.path.join(
        out_dir,
        f"{count:03d}.jpg"
    )

    # Guardar la fotografía.
    if not cv2.imwrite(filepath, face_crop):
        return count

    return count + 1