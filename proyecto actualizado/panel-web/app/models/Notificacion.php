
<?php

require_once __DIR__ . '/../../config/database.php';

class Notificacion
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::getConexion();
    }

    public function historial(): array
    {
        $sql = "SELECT
                    n.id,
                    n.asunto,
                    n.mensaje,
                    n.correo_destino,
                    n.estado,
                    n.intentos,
                    n.error_envio,
                    n.fecha_creacion,
                    n.fecha_envio,
                    t.nombre AS tutor,
                    a.nombre AS alumno,
                    au.nombre AS aula,
                    p.nombre AS profesor

                FROM notificaciones n

                LEFT JOIN bitacora_recogida b
                    ON n.bitacora_id = b.id

                LEFT JOIN tutores t
                    ON b.tutor_id = t.id

                LEFT JOIN alumnos a
                    ON b.alumno_id = a.id

                LEFT JOIN aulas au
                    ON a.aula_id = au.id

                LEFT JOIN profesores p
                    ON n.profesor_id = p.id

                ORDER BY n.id DESC";

        $stmt = $this->db->query($sql);

        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function estadisticas(): array
    {
        $sql = "SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(estado = 'enviada'), 0) AS enviadas,
                    COALESCE(SUM(estado = 'pendiente'), 0) AS pendientes,
                    COALESCE(SUM(estado = 'fallida'), 0) AS fallidas

                FROM notificaciones";

        $stmt = $this->db->query($sql);

        return $stmt->fetch(PDO::FETCH_ASSOC);
    }
}
