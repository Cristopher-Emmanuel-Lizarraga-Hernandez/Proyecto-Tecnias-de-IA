"""Acceso a MySQL para Pase Inteligente Escolar."""

import os
from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error


DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "pase_inteligente_escolar")


class Database:
    def __init__(self):
        self.config = {
            "host": DB_HOST,
            "user": DB_USER,
            "password": DB_PASSWORD,
            "database": DB_NAME,
        }

        with self._conn():
            pass

    @contextmanager
    def _conn(self):
        conn = None
        try:
            conn = mysql.connector.connect(**self.config)
            yield conn
            conn.commit()
        except Error as error:
            raise RuntimeError(
                f"No se pudo conectar a MySQL ({DB_HOST}/{DB_NAME}). "
                f"Verifica XAMPP/MySQL y el esquema de la base. Detalle: {error}"
            ) from error
        finally:
            if conn is not None and conn.is_connected():
                conn.close()

    def registrar_alumno(self, nombre, grupo=None):
        with self._conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO alumnos (nombre, grupo) VALUES (%s, %s)",
                (nombre, grupo),
            )
            return cur.lastrowid

    def listar_alumnos(self):
        with self._conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM alumnos")
            return cur.fetchall()

    def registrar_tutor(self, nombre, alumno_id, embedding_label, parentesco="tutor"):
        with self._conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO tutores (nombre, alumno_id, embedding_label, parentesco)
                VALUES (%s, %s, %s, %s)
                """,
                (nombre, alumno_id, embedding_label, parentesco),
            )
            return cur.lastrowid

    def buscar_tutor_por_label(self, embedding_label):
        with self._conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT t.*, a.nombre AS alumno_nombre
                FROM tutores t
                JOIN alumnos a ON t.alumno_id = a.id
                WHERE t.embedding_label = %s
                """,
                (embedding_label,),
            )
            return cur.fetchone()

    def siguiente_embedding_label(self):
        with self._conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(MAX(embedding_label), -1) + 1 FROM tutores")
            return cur.fetchone()[0]

    def registrar_recogida(self, tutor_id, alumno_id, confianza, autorizado):
        with self._conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO bitacora_recogida
                    (tutor_id, alumno_id, confianza, autorizado)
                VALUES (%s, %s, %s, %s)
                """,
                (tutor_id, alumno_id, confianza, int(autorizado)),
            )

    def obtener_destino(self, tutor_id):
        with self._conn() as conn:
            cur = conn.cursor(dictionary=True)
            return self._consultar_destino(cur, tutor_id)

    @staticmethod
    def _consultar_destino(cur, tutor_id):
        cur.execute(
            """
            SELECT t.id AS tutor_id,
                   t.nombre AS tutor_nombre,
                   a.id AS alumno_id,
                   a.nombre AS alumno_nombre,
                   au.nombre AS aula,
                   p.id AS profesor_id,
                   p.correo
            FROM tutores t
            JOIN alumnos a ON a.id = t.alumno_id
            JOIN aulas au ON au.id = a.aula_id
            JOIN profesores p ON p.id = au.profesor_id
            WHERE t.id = %s AND p.activo = 1
            """,
            (tutor_id,),
        )
        return cur.fetchone()

    def crear_aviso(self, destino, confianza, asunto, mensaje):
        with self._conn() as conn:
            cur = conn.cursor()
            return self._insertar_aviso(cur, destino, confianza, asunto, mensaje)

    @staticmethod
    def _insertar_aviso(cur, destino, confianza, asunto, mensaje):
        cur.execute(
            """
            INSERT INTO bitacora_recogida
                (tutor_id, alumno_id, confianza, autorizado)
            VALUES (%s, %s, %s, 0)
            """,
            (destino["tutor_id"], destino["alumno_id"], confianza),
        )
        bitacora_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO notificaciones
                (bitacora_id, profesor_id, correo_destino, asunto, mensaje, estado, intentos)
            VALUES (%s, %s, %s, %s, %s, 'pendiente', 1)
            """,
            (
                bitacora_id,
                destino["profesor_id"],
                destino["correo"],
                asunto,
                mensaje,
            ),
        )
        return cur.lastrowid

    def crear_aviso_controlado(
        self, tutor_id, correo_prueba=None, *, profesor_desde_panel=False
    ):
        """Reserva un aviso por tutor cada cinco minutos."""
        with self._conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT id FROM tutores WHERE id = %s FOR UPDATE", (tutor_id,))
            if not cur.fetchone():
                return None, "Tutor inexistente."

            cur.execute(
                """
                SELECT n.id
                FROM notificaciones n
                JOIN bitacora_recogida b ON b.id = n.bitacora_id
                WHERE b.tutor_id = %s
                  AND n.fecha_creacion >= NOW() - INTERVAL 5 MINUTE
                LIMIT 1
                """,
                (tutor_id,),
            )
            if cur.fetchone():
                return None, "Ya existe un aviso en los ultimos cinco minutos."

            destino = self._consultar_destino(cur, tutor_id)
            if not destino:
                return None, "Sin aula o profesor activo."

            correo_destino = (destino["correo"] or "").strip()
            if not correo_destino:
                return None, "El profesor no tiene correo registrado."

            if correo_prueba is not None and not profesor_desde_panel:
                permitidos = {
                    correo.strip().casefold()
                    for correo in os.getenv("SMTP_TEST_RECIPIENTS", "").split(",")
                    if correo.strip()
                }
                if correo_destino.casefold() not in permitidos:
                    return None, "El destinatario no esta autorizado para las pruebas."

            asunto = "Aviso de llegada - Pase Inteligente Escolar"
            mensaje = (
                f"Ha llegado un tutor para recoger al alumno {destino['alumno_nombre']}, "
                f"del aula {destino['aula']}.\n\n"
                "La entrega requiere la comprobacion final del personal escolar."
            )

            if correo_prueba is not None or profesor_desde_panel:
                asunto = "PRUEBA - Posible llegada al kiosco escolar"
                mensaje = (
                    "Aviso experimental: el kiosco obtuvo una posible coincidencia facial.\n\n"
                    "La identidad no ha sido verificada.\n\n"
                    "Acuda al punto de recogida y compruebe la identidad "
                    "y autorizacion presencialmente.\n\n"
                    "Este aviso no autoriza ninguna entrega."
                )

            destino["correo"] = correo_destino
            aviso_id = self._insertar_aviso(cur, destino, None, asunto, mensaje)
            return (aviso_id, correo_destino, asunto, mensaje), None

    def finalizar_aviso(self, aviso_id, enviado, error=None):
        with self._conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE notificaciones
                SET estado = %s,
                    error_envio = %s,
                    fecha_envio = CASE WHEN %s = 1 THEN NOW() ELSE NULL END
                WHERE id = %s AND estado = 'pendiente'
                """,
                ("enviada" if enviado else "fallida", error, int(enviado), aviso_id),
            )

    def historial(self, limite=20):
        with self._conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT b.fecha_hora,
                       t.nombre AS tutor,
                       a.nombre AS alumno,
                       b.confianza,
                       b.autorizado
                FROM bitacora_recogida b
                LEFT JOIN tutores t ON b.tutor_id = t.id
                LEFT JOIN alumnos a ON b.alumno_id = a.id
                ORDER BY b.fecha_hora DESC
                LIMIT %s
                """,
                (limite,),
            )
            return cur.fetchall()


if __name__ == "__main__":
    db = Database()
    print("Conexion exitosa.")
    print("Alumnos registrados:", db.listar_alumnos())
    print("Historial:", db.historial())