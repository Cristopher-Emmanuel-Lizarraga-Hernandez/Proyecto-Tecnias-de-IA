"""
detector.py — Detección facial mediante Haar Cascade.
"""

import cv2

cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)

_detector = None


def _cargar_detector():
    global _detector

    if _detector is None:

        _detector = cv2.CascadeClassifier(
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        if _detector.empty():
            raise RuntimeError(
                "No se pudo cargar Haar Cascade."
            )

    return _detector


def detectar_rostros(frame_bgr, confianza_minima=0.6):

    detector = _cargar_detector()

    alto, ancho = frame_bgr.shape[:2]

    escala = min(
        1.0,
        320 / ancho,
        240 / alto
    )

    nuevo_ancho = max(1, int(ancho * escala))
    nuevo_alto = max(1, int(alto * escala))

    reducido = cv2.resize(
        frame_bgr,
        (nuevo_ancho, nuevo_alto)
    )

    gris = cv2.cvtColor(
        reducido,
        cv2.COLOR_BGR2GRAY
    )

    rostros = detector.detectMultiScale(
        gris,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    escala_x = nuevo_ancho / ancho
    escala_y = nuevo_alto / alto

    resultados = []

    for x, y, w, h in rostros:

        x1 = max(0, int(x / escala_x))
        y1 = max(0, int(y / escala_y))

        x2 = min(ancho, int((x + w) / escala_x))
        y2 = min(alto, int((y + h) / escala_y))

        if x2 <= x1 or y2 <= y1:
            continue

        resultados.append((
            x1,
            y1,
            x2 - x1,
            y2 - y1,
            1.0
        ))

    return resultados


def recortar_rostro_gris(frame_bgr, caja, tamano=200):

    x, y, w, h, _ = caja

    gris = cv2.cvtColor(
        frame_bgr,
        cv2.COLOR_BGR2GRAY
    )

    recorte = gris[y:y + h, x:x + w]

    if recorte.size == 0:
        raise ValueError("Recorte facial vacío.")

    return cv2.resize(
        recorte,
        (tamano, tamano)
    )