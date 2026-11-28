
<?php

require_once __DIR__ . '/../models/Notificacion.php';

class NotificacionController
{
    public function index(): void
    {
        requerirLogin();

        $usuario = usuarioActual();

        if (($usuario['rol'] ?? '') !== 'admin') {
            http_response_code(403);
            exit('Acceso no autorizado.');
        }

        $modelo = new Notificacion();

        $notificaciones = $modelo->historial();

        $estadisticas = $modelo->estadisticas();

        require __DIR__ . '/../views/notificaciones/index.php';
    }
}
