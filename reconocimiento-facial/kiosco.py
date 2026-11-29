
"""
kiosco.py - Pase Inteligente Escolar.

Kiosco experimental para demostraciones academicas.
Solo adultos voluntarios y registros ficticios.
No autoriza entregas escolares.
"""

import argparse
import json
import math
import os
import subprocess
import time
import re
import unicodedata

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

from database import Database
from correo import enviar_correo


# ==========================================
# CONFIGURACION GENERAL
# ==========================================

BASE = Path(__file__).resolve().parent

VENTANA = "Pase Inteligente Escolar"

ANCHO_INTERFAZ = 1000
ALTO_INTERFAZ = 760


# ==========================================
# NORMALIZAR NOMBRES
# ==========================================

def slug(nombre):

    nombre = unicodedata.normalize(
        "NFKD", nombre
    ).encode("ascii", "ignore").decode()

    return re.sub(
        r"[^A-Za-z0-9]+", "_", nombre
    ).strip("_").casefold()


# ==========================================
# CARGAR MODELO LBPH
# ==========================================

def cargar_modelo():

    mapa = json.loads(
        (BASE / "models" / "labels.json").read_text(
            encoding="utf-8"
        )
    )

    prefijos = [
        int(v.split("_", 1)[0])
        for v in mapa.values()
    ]

    if not prefijos or len(set(prefijos)) != len(prefijos):

        raise RuntimeError(
            "Etiquetas vacias o repetidas."
        )

    modelo = cv2.face.LBPHFaceRecognizer_create()

    modelo.read(
        str(BASE / "models" / "lbph_model.yml")
    )

    if set(map(int, modelo.getLabels().flatten())) != set(map(int, mapa)):

        raise RuntimeError(
            "El modelo y labels.json no coinciden."
        )

    return modelo, mapa


# ==========================================
# ENVIAR NOTIFICACION DE PRUEBA
# ==========================================

def cargar_emisor_smtp():
    usuario = os.getenv("SMTP_USER", "").strip()
    clave = "".join(os.getenv("SMTP_PASSWORD", "").split())

    if not (usuario and clave):
        datos_locales = os.getenv("LOCALAPPDATA")
        if os.name != "nt" or not datos_locales:
            return ""

        ruta = Path(datos_locales) / "PaseInteligenteEscolar" / "smtp.xml"
        if not ruta.is_file():
            return ""

        comando = """
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ruta = Join-Path $env:LOCALAPPDATA 'PaseInteligenteEscolar/smtp.xml'
$credencial = Import-Clixml -LiteralPath $ruta
@{
    usuario = $credencial.UserName
    clave = $credencial.GetNetworkCredential().Password
} | ConvertTo-Json -Compress
"""
        try:
            resultado = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", comando],
                capture_output=True,
                encoding="utf-8",
                check=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            credencial = json.loads(resultado.stdout)
            usuario = credencial["usuario"].strip()
            clave = "".join(credencial["clave"].split())
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, AttributeError):
            print("No se pudo cargar smtp.xml. Revisa que se guardo con este usuario de Windows.")
            return ""

    if not (usuario and clave):
        return ""

    os.environ["SMTP_USER"] = usuario
    os.environ["SMTP_PASSWORD"] = clave
    return usuario


def avisar_prueba(etiqueta, carpeta, correo_prueba, profesor_desde_panel=False):

    try:

        db = Database()

        tutor = db.buscar_tutor_por_label(etiqueta)

        if not tutor or slug(tutor["nombre"]) != slug(
            carpeta.split("_", 1)[1]
        ):

            return "Registro no coincide. Consulte al personal."

        aviso, error = db.crear_aviso_controlado(
            tutor["id"],
            correo_prueba=correo_prueba,
            profesor_desde_panel=profesor_desde_panel
        )

        if not aviso:

            print(error)

            return "Aviso bloqueado. Consulte al personal."

        aviso_id, correo, asunto, mensaje = aviso

        try:

            enviar_correo(
                correo,
                asunto,
                mensaje
            )

        except Exception as exc:

            db.finalizar_aviso(
                aviso_id,
                False,
                type(exc).__name__
            )

            return "Error de envio. Consulte al personal."

        db.finalizar_aviso(
            aviso_id,
            True
        )

        print(f"Aviso {aviso_id} enviado correctamente.")

        return "Aviso de prueba enviado. Espere al personal."

    except Exception as exc:

        print(
            "Error del servicio:",
            type(exc).__name__
        )

        return "Servicio no disponible. Consulte al personal."


# ==========================================
# NUEVA INTERFAZ GRAFICA
# ==========================================

def dibujar_interfaz(frame, cajas, estado):

    # Colores BGR

    FONDO = (42, 23, 15)
    PANEL = (59, 41, 30)

    BLANCO = (255, 255, 255)
    GRIS = (184, 163, 148)

    AZUL = (250, 165, 96)
    VERDE = (128, 222, 74)
    AMARILLO = (50, 210, 250)
    ROJO = (100, 100, 248)

    ancho = ANCHO_INTERFAZ
    alto = ALTO_INTERFAZ

    fuente = cv2.FONT_HERSHEY_SIMPLEX

    interfaz = np.full(
        (alto, ancho, 3),
        FONDO,
        dtype=np.uint8
    )

    # ------------------------------------------
    # FUNCION PARA CENTRAR TEXTOS
    # ------------------------------------------

    def centrar(texto, y, escala, color, grosor=1):

        while (
            cv2.getTextSize(
                texto,
                fuente,
                escala,
                grosor
            )[0][0] > ancho - 60
            and escala > 0.2
        ):

            escala -= 0.05

        medidas = cv2.getTextSize(
            texto,
            fuente,
            escala,
            grosor
        )[0]

        x = (ancho - medidas[0]) // 2

        cv2.putText(
            interfaz,
            texto,
            (x, y),
            fuente,
            escala,
            color,
            grosor,
            cv2.LINE_AA
        )

    # ------------------------------------------
    # ENCABEZADO
    # ------------------------------------------

    cv2.rectangle(
        interfaz,
        (0, 0),
        (ancho, 100),
        PANEL,
        -1
    )

    cv2.rectangle(
        interfaz,
        (0, 0),
        (ancho, 5),
        AZUL,
        -1
    )

    centrar(
        "PASE INTELIGENTE ESCOLAR",
        43,
        0.95,
        BLANCO,
        2
    )

    centrar(
        "Sistema de avisos de llegada",
        76,
        0.58,
        GRIS
    )

    # ------------------------------------------
    # DETERMINAR ESTADO VISUAL
    # ------------------------------------------

    color = AZUL

    titulo = "BIENVENIDO"

    mensaje = (
        "Coloque su rostro frente a la camara."
    )

    estado_min = estado.lower()

    if "aviso de prueba enviado" in estado_min:

        color = VERDE
        titulo = "AVISO ENVIADO"

        mensaje = (
            "Por favor, espere al personal escolar."
        )

    elif "posible coincidencia. sin envio" in estado_min:

        color = VERDE
        titulo = "POSIBLE COINCIDENCIA"

        mensaje = (
            "Modo de prueba sin envio de correo."
        )

    elif "procesando" in estado_min:

        color = AMARILLO
        titulo = "ENVIANDO AVISO"

        mensaje = (
            "Procesando notificacion de prueba..."
        )

    elif "comprobando" in estado_min:

        color = AMARILLO
        titulo = "COMPROBANDO"

        mensaje = (
            "Mantenga su rostro frente a la camara."
        )

    elif "bloqueado" in estado_min:

        color = AMARILLO
        titulo = "AVISO BLOQUEADO"

        mensaje = (
            "Consulte al personal escolar."
        )

    elif "sin coincidencia" in estado_min:

        color = ROJO
        titulo = "SIN COINCIDENCIA"

        mensaje = (
            "Acuda con el personal escolar."
        )

    elif "solo una persona" in estado_min:

        color = AMARILLO
        titulo = "UNA PERSONA A LA VEZ"

        mensaje = (
            "Coloquese individualmente frente a la camara."
        )

    elif any(p in estado_min for p in (
        "error",
        "no disponible",
        "no coincide"
    )):

        color = ROJO
        titulo = "AVISO DEL SISTEMA"
        mensaje = estado

    # ------------------------------------------
    # VIDEO DE LA CAMARA
    # ------------------------------------------

    video = frame.copy()

    for x1, y1, x2, y2 in cajas:

        cv2.rectangle(
            video,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

    h, w = video.shape[:2]

    escala = min(
        760 / w,
        430 / h
    )

    nuevo_ancho = max(
        1, int(w * escala)
    )

    nuevo_alto = max(
        1, int(h * escala)
    )

    video = cv2.resize(
        video,
        (nuevo_ancho, nuevo_alto)
    )

    x = (ancho - nuevo_ancho) // 2

    y = 145 + (
        430 - nuevo_alto
    ) // 2

    interfaz[
        y:y + nuevo_alto,
        x:x + nuevo_ancho
    ] = video

    # Marco exterior de la camara

    cv2.rectangle(
        interfaz,
        (x - 3, y - 3),
        (
            x + nuevo_ancho + 3,
            y + nuevo_alto + 3
        ),
        AZUL,
        2
    )

    # ------------------------------------------
    # INDICADOR DE CAMARA ACTIVA
    # ------------------------------------------

    cv2.circle(
        interfaz,
        (40, 123),
        6,
        VERDE,
        -1
    )

    cv2.putText(
        interfaz,
        "CAMARA ACTIVA",
        (55, 128),
        fuente,
        0.45,
        BLANCO,
        1,
        cv2.LINE_AA
    )

    # Indicador del modo experimental

    cv2.putText(
        interfaz,
        "PUNTO DE ACCESO ESCOLAR",
        (710, 128),
        fuente,
        0.45,
        GRIS,
        1,
        cv2.LINE_AA
    )

    # ------------------------------------------
    # PANEL DE ESTADO
    # ------------------------------------------

    cv2.rectangle(
        interfaz,
        (40, 590),
        (960, 690),
        PANEL,
        -1
    )

    cv2.rectangle(
        interfaz,
        (40, 590),
        (47, 690),
        color,
        -1
    )

    centrar(
        titulo,
        630,
        0.95,
        color,
        2
    )

    centrar(
        mensaje,
        665,
        0.58,
        BLANCO
    )

    # ------------------------------------------
    # PIE DE PAGINA
    # ------------------------------------------

    cv2.line(
        interfaz,
        (30, 710),
        (970, 710),
        PANEL,
        2
    )

    cv2.putText(
        interfaz,
        "MODO EXPERIMENTAL",
        (30, 740),
        fuente,
        0.45,
        GRIS,
        1,
        cv2.LINE_AA
    )

    centrar(
        time.strftime("%d/%m/%Y  %H:%M:%S"),
        740,
        0.5,
        BLANCO
    )

    cv2.putText(
        interfaz,
        "F: Pantalla completa | Q: Salir",
        (690, 740),
        fuente,
        0.45,
        GRIS,
        1,
        cv2.LINE_AA
    )

    return interfaz


# ==========================================
# EJECUTAR KIOSCO
# ==========================================

def elegir_camara(indice):
    if indice is not None:
        return indice

    print("Buscando camaras disponibles...", flush=True)
    disponibles = {}

    # OpenCV usa indices para las camaras en Windows.
    for candidato in range(6):
        camara = None
        try:
            camara = cv2.VideoCapture(candidato, cv2.CAP_MSMF)
            if camara.isOpened():
                ok, imagen = camara.read()
                if ok and imagen is not None and imagen.size:
                    alto, ancho = imagen.shape[:2]
                    disponibles[candidato] = (ancho, alto)
        except cv2.error:
            continue
        finally:
            if camara is not None:
                camara.release()

    if not disponibles:
        raise RuntimeError(
            "No se encontro una camara utilizable en los indices del 0 al 5."
        )

    if len(disponibles) == 1:
        indice = next(iter(disponibles))
        print(f"Camara seleccionada automaticamente: {indice}.")
        return indice

    print("Camaras disponibles:")
    for candidato, (ancho, alto) in disponibles.items():
        print(f"  {candidato}: {ancho} x {alto}")

    while True:
        try:
            respuesta = input("Escribe el numero de la camara que quieres usar: ").strip()
        except EOFError as error:
            raise RuntimeError("Indica un indice al iniciar con --camara.") from error

        try:
            indice = int(respuesta)
        except ValueError:
            print("Escribe uno de los numeros de la lista.")
            continue

        if indice in disponibles:
            return indice
        print("Escribe uno de los numeros de la lista.")


def ejecutar(args):

    # Limitar recursos de OpenCV

    cv2.setNumThreads(2)
    cv2.ocl.setUseOpenCL(False)

    # Cargar detector Haar Cascade

    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades
        + "haarcascade_frontalface_default.xml"
    )

    if detector.empty():

        raise RuntimeError(
            "No se pudo cargar Haar Cascade."
        )

    # Cargar modelo y etiquetas

    modelo, mapa = cargar_modelo()

    # Configuracion SMTP

    envio_explicito = getattr(args, "enviar_aviso", False)
    solo_escanear = getattr(args, "solo_escanear", False)
    profesor_desde_panel = not (args.enviar_prueba or solo_escanear)
    enviar_aviso = args.enviar_prueba or profesor_desde_panel
    correo_prueba = ""

    if enviar_aviso:
        correo_prueba = cargar_emisor_smtp()
        if not correo_prueba:
            if args.enviar_prueba or envio_explicito:
                raise RuntimeError("No hay credencial SMTP del emisor configurada.")
            print("Sin credencial SMTP. El kiosco abrira para escanear sin enviar correo.")
            enviar_aviso = False

        if args.enviar_prueba and not os.getenv("SMTP_TEST_RECIPIENTS", "").strip():
            raise RuntimeError("Configura SMTP_TEST_RECIPIENTS.")

    # Abrir camara

    indice_camara = elegir_camara(args.camara)
    cap = cv2.VideoCapture(indice_camara, cv2.CAP_MSMF)

    if not cap.isOpened():

        cap.release()

        raise RuntimeError(
            f"No se pudo abrir la camara {indice_camara}."
        )

    # Crear ventana

    cv2.namedWindow(
        VENTANA,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        VENTANA,
        ANCHO_INTERFAZ,
        ALTO_INTERFAZ
    )

    pantalla_completa = False

    # Variables del reconocimiento

    ultimo = -1.0
    anterior = None
    consecutivos = 0
    ausencia = 0
    bloqueado = False

    cajas = []

    estado = (
        "Coloque su rostro frente a la camara"
    )

    tarea = None

    pool = ThreadPoolExecutor(
        max_workers=1
    )

    print("========================================")
    print("      PASE INTELIGENTE ESCOLAR")
    print("========================================")
    print("Camara iniciada correctamente.")

    if enviar_aviso:
        print("Modo de notificaciones experimentales.")
    else:
        print("Modo de prueba sin envio de correo.")

    print("F: Pantalla completa")
    print("Q: Salir")
    print("========================================")

    try:

        while True:

            ok, frame = cap.read()

            if not ok:

                print(
                    "No se pudo leer la camara."
                )

                break

            ahora = time.monotonic()

            # ------------------------------------------
            # COMPROBAR RESULTADO DEL ENVIO
            # ------------------------------------------

            if tarea is not None and tarea.done():

                estado = tarea.result()
                tarea = None

            # ------------------------------------------
            # DETECCION CADA 0.5 SEGUNDOS
            # ------------------------------------------

            if ahora - ultimo >= 0.5:

                ultimo = ahora

                alto, ancho = frame.shape[:2]

                escala = min(
                    1.0,
                    320 / ancho,
                    240 / alto
                )

                reducido = cv2.resize(
                    frame,
                    (
                        max(1, int(ancho * escala)),
                        max(1, int(alto * escala))
                    )
                )

                gris = cv2.cvtColor(
                    reducido,
                    cv2.COLOR_BGR2GRAY
                )

                sx = reducido.shape[1] / ancho
                sy = reducido.shape[0] / alto

                rostros = detector.detectMultiScale(
                    gris,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30)
                )

                cajas = [

                    (
                        int(x / sx),
                        int(y / sy),

                        min(
                            ancho,
                            int((x + w) / sx)
                        ),

                        min(
                            alto,
                            int((y + h) / sy)
                        )
                    )

                    for x, y, w, h in rostros

                ]

                # ------------------------------------------
                # SI NO HAY ROSTROS
                # ------------------------------------------

                if not cajas:

                    ausencia += 1

                    anterior = None
                    consecutivos = 0

                    if ausencia >= 4 and tarea is None:

                        bloqueado = False

                        estado = (
                            "Coloque su rostro frente a la camara"
                        )

                # ------------------------------------------
                # SI HAY ROSTROS
                # ------------------------------------------

                else:

                    ausencia = 0

                    if not bloqueado and tarea is None:

                        if len(cajas) != 1:

                            anterior = None
                            consecutivos = 0

                            estado = (
                                "Solo una persona frente a la camara"
                            )

                        else:

                            x1, y1, x2, y2 = cajas[0]

                            recorte = frame[
                                y1:y2,
                                x1:x2
                            ]

                            if recorte.size:

                                cara = cv2.resize(

                                    cv2.cvtColor(
                                        recorte,
                                        cv2.COLOR_BGR2GRAY
                                    ),

                                    (200, 200)

                                )

                                # Reconocimiento LBPH

                                etiqueta, distancia = (
                                    modelo.predict(cara)
                                )

                                carpeta = mapa.get(
                                    str(etiqueta)
                                )

                                # Validar posible coincidencia

                                if (
                                    carpeta
                                    and math.isfinite(distancia)
                                    and distancia < args.umbral
                                ):

                                    if anterior == etiqueta:

                                        consecutivos += 1

                                    else:

                                        consecutivos = 1

                                    anterior = etiqueta

                                    estado = (
                                        "Comprobando posible coincidencia..."
                                    )

                                    # Cinco coincidencias consecutivas

                                    if consecutivos >= 5:

                                        bloqueado = True

                                        if enviar_aviso:

                                            estado = (
                                                "Procesando aviso de prueba..."
                                            )

                                            tarea = pool.submit(

                                                avisar_prueba,

                                                int(
                                                    carpeta.split(
                                                        "_", 1
                                                    )[0]
                                                ),

                                                carpeta,

                                                correo_prueba,
                                                profesor_desde_panel

                                            )

                                        else:

                                            estado = (
                                                "Posible coincidencia. "
                                                "Sin envio de correo."
                                            )

                                else:

                                    anterior = None
                                    consecutivos = 0

                                    estado = (
                                        "Sin coincidencia. "
                                        "Consulte al personal."
                                    )

            # ------------------------------------------
            # MOSTRAR NUEVA INTERFAZ
            # ------------------------------------------

            interfaz = dibujar_interfaz(
                frame,
                cajas,
                estado
            )

            cv2.imshow(
                VENTANA,
                interfaz
            )

            tecla = cv2.waitKey(15) & 0xFF

            # Cerrar kiosco

            if tecla in (
                ord("q"),
                ord("Q"),
                27
            ):

                break

            # Activar o desactivar pantalla completa

            if tecla in (
                ord("f"),
                ord("F")
            ):

                pantalla_completa = (
                    not pantalla_completa
                )

                cv2.setWindowProperty(

                    VENTANA,

                    cv2.WND_PROP_FULLSCREEN,

                    cv2.WINDOW_FULLSCREEN

                    if pantalla_completa

                    else cv2.WINDOW_NORMAL

                )

            # Detectar cierre de ventana

            if cv2.getWindowProperty(
                VENTANA,
                cv2.WND_PROP_VISIBLE
            ) < 1:

                break

    finally:

        cap.release()

        cv2.destroyAllWindows()

        pool.shutdown(wait=True)

        print("Kiosco cerrado correctamente.")


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

if __name__ == "__main__":

    p = argparse.ArgumentParser(
        description=__doc__
    )

    p.add_argument(
        "--camara",
        type=int,
        help="Indice de camara. Si se omite, busca las disponibles."
    )

    p.add_argument(
        "--umbral",
        type=float,
        default=60,
        help="Distancia LBPH experimental, no porcentaje"
    )

    modo_envio = p.add_mutually_exclusive_group()
    modo_envio.add_argument(
        "--enviar-prueba",
        action="store_true",
        help="Solo datos ficticios y destinatarios autorizados"
    )

    modo_envio.add_argument(
        "--enviar-aviso",
        action="store_true",
        help="Enviar el aviso experimental al profesor activo asignado en el panel"
    )

    modo_envio.add_argument(
        "--solo-escanear",
        action="store_true",
        help="Probar la camara y el reconocimiento sin enviar correo"
    )

    args = p.parse_args()

    if args.camara is not None and args.camara < 0:
        p.error("El indice de camara debe ser cero o mayor.")

    if (
        not math.isfinite(args.umbral)
        or not 0 < args.umbral <= 65
    ):

        p.error(
            "Umbral experimental fuera de rango."
        )

    ejecutar(args)
