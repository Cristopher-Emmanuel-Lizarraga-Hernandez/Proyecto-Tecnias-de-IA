<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bitácora | Pase Inteligente Escolar</title>
    <link rel="stylesheet" href="estilos.css">
</head>
<body>
<?php require __DIR__ . '/../../partials/nav.php'; ?>

<main class="contenedor contenedor-amplio">
    <h1>Bitácora de eventos</h1>
    <p>Los avisos de llegada requieren que el personal compruebe la identidad y la autorización de recogida de forma presencial.</p>
    <p>Se muestran hasta 200 eventos recientes.</p>

    <?php if ($registros): ?>
        <?php require __DIR__ . '/../../partials/tabla-bitacora.php'; ?>
    <?php else: ?>
        <p class="alerta">Aún no hay eventos registrados.</p>
    <?php endif; ?>
</main>
</body>
</html>
