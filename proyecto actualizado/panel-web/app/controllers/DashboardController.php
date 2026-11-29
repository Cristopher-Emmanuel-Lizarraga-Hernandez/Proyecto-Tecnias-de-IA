<?php

require_once __DIR__ . '/../models/BitacoraRecogida.php';

class DashboardController
{
    public function index(): void
    {
        $bitacora = new BitacoraRecogida();
        $totales = $bitacora->resumenHoy();
        $registros = $bitacora->historial(200);

        require __DIR__ . '/../views/dashboard/index.php';
    }
}
