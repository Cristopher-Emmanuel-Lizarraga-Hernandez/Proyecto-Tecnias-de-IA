
<?php

require_once __DIR__ . '/../models/BitacoraRecogida.php';

class BitacoraController
{
    private BitacoraRecogida $bitacora;

    public function __construct()
    {
        $this->bitacora = new BitacoraRecogida();
    }

    public function index(): void
    {
        requerirLogin();

        $registros = $this->bitacora->historial(200);

        require __DIR__ . '/../views/bitacora/historial.php';
    }
}
