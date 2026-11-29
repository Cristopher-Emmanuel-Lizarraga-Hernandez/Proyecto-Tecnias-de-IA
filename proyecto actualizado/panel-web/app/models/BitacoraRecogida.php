<?php

require_once __DIR__ . '/../../config/database.php';

class BitacoraRecogida
{
    private const TIPO_EVENTO_SQL = "
        CASE
            WHEN n.bitacora_id IS NOT NULL THEN 'aviso'
            WHEN b.autorizado = 1 THEN 'autorizacion'
            ELSE 'no_autorizado'
        END
    ";

    private PDO $db;

    public function __construct()
    {
        $this->db = Database::getConexion();
    }

    public function historial(int $limite = 50): array
    {
        $tipoEvento = self::TIPO_EVENTO_SQL;
        $stmt = $this->db->prepare(
            "SELECT b.id, b.fecha_hora, t.nombre AS tutor, a.nombre AS alumno,
                    a.grupo, b.confianza, b.autorizado, $tipoEvento AS tipo_evento
             FROM bitacora_recogida b
             LEFT JOIN notificaciones n ON n.bitacora_id = b.id
             LEFT JOIN tutores t ON b.tutor_id = t.id
             LEFT JOIN alumnos a ON b.alumno_id = a.id
             ORDER BY b.fecha_hora DESC, b.id DESC
             LIMIT :limite"
        );
        $stmt->bindValue(':limite', $limite, PDO::PARAM_INT);
        $stmt->execute();
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function resumenHoy(): array
    {
        $tipoEvento = self::TIPO_EVENTO_SQL;
        $stmt = $this->db->query(
            "SELECT $tipoEvento AS tipo_evento, COUNT(*) AS total
             FROM bitacora_recogida b
             LEFT JOIN notificaciones n ON n.bitacora_id = b.id
             WHERE b.fecha_hora >= CURDATE()
               AND b.fecha_hora < CURDATE() + INTERVAL 1 DAY
             GROUP BY tipo_evento"
        );

        $totales = ['aviso' => 0, 'autorizacion' => 0, 'no_autorizado' => 0];
        foreach ($stmt->fetchAll(PDO::FETCH_ASSOC) as $fila) {
            $totales[$fila['tipo_evento']] = (int) $fila['total'];
        }

        return $totales;
    }
}
