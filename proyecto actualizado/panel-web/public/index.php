
<?php

/**
 * Front controller.
 * Enrutamiento mediante controller y action.
 */

require_once __DIR__ . '/../app/helpers/seguridad.php';

iniciarSesionSegura();

$controllerNombre = $_GET['controller'] ?? 'dashboard';

$accion = $_GET['action'] ?? 'index';


$mapaControladores = [

    'aula' => __DIR__ . '/../app/controllers/AulaController.php',

    'profesor' => __DIR__ . '/../app/controllers/ProfesorController.php',

    'dashboard' => __DIR__ . '/../app/controllers/DashboardController.php',

    'tutor' => __DIR__ . '/../app/controllers/TutorController.php',

    'bitacora' => __DIR__ . '/../app/controllers/BitacoraController.php',

    'auth' => __DIR__ . '/../app/controllers/AuthController.php',

    'notificacion' => __DIR__ . '/../app/controllers/NotificacionController.php',

];


$mapaClases = [

    'aula' => 'AulaController',

    'profesor' => 'ProfesorController',

    'dashboard' => 'DashboardController',

    'tutor' => 'TutorController',

    'bitacora' => 'BitacoraController',

    'auth' => 'AuthController',

    'notificacion' => 'NotificacionController',

];


$accionesPublicas = [

    'auth' => ['login', 'autenticar'],

];


if (
    !is_string($controllerNombre)
    || !isset($mapaControladores[$controllerNombre])
) {

    http_response_code(404);

    die('Controlador no encontrado');

}


if (
    !is_string($accion)
    || !preg_match('/^[a-z][A-Za-z0-9]*$/', $accion)
) {

    http_response_code(404);

    die('Acción no encontrada');

}


if (
    !in_array(
        $accion,
        $accionesPublicas[$controllerNombre] ?? [],
        true
    )
) {

    requerirLogin();

}


// Acciones permitidas para profesores

if (
    $controllerNombre === 'profesor'
    && !in_array(
        $accion,
        ['index', 'editar', 'registrar', 'actualizar', 'cambiarEstado'],
        true
    )
) {

    http_response_code(404);

    exit('Acción no encontrada');

}


// Acciones permitidas para aulas

if (
    $controllerNombre === 'aula'
    && !in_array(
        $accion,
        ['index', 'editar', 'registrar', 'actualizar'],
        true
    )
) {

    http_response_code(404);

    exit('Acción no encontrada');

}


// Acciones permitidas para notificaciones

if (
    $controllerNombre === 'notificacion'
    && $accion !== 'index'
) {

    http_response_code(404);

    exit('Acción no encontrada');

}


// Cargar controlador

require_once $mapaControladores[$controllerNombre];

$clase = $mapaClases[$controllerNombre];

$controller = new $clase();


if (
    !method_exists($controller, $accion)
    || !is_callable([$controller, $accion])
) {

    http_response_code(404);

    die('Acción no encontrada');

}


$controller->$accion();
