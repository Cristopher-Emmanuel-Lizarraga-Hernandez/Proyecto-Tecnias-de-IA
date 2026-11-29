<?php
$usuarioNav = usuarioActual();
$enlacesNav = [
    'dashboard' => 'Dashboard',
    'tutor' => 'Tutores',
    'bitacora' => 'Bitácora',
];

if (($usuarioNav['rol'] ?? '') === 'admin') {
    $enlacesNav += [
        'profesor' => 'Profesores',
        'aula' => 'Aulas',
        'notificacion' => 'Notificaciones',
    ];
}

$seccionNav = $_GET['controller'] ?? 'dashboard';
?>

<nav class="nav" aria-label="Menú principal">
    <strong class="nav-marca">Pase Inteligente Escolar</strong>

    <?php foreach ($enlacesNav as $rutaNav => $etiquetaNav): ?>
        <a href="index.php?controller=<?= h($rutaNav) ?>&amp;action=index"
           <?= $seccionNav === $rutaNav ? 'aria-current="page"' : '' ?>>
            <?= h($etiquetaNav) ?>
        </a>
    <?php endforeach; ?>

    <?php if ($usuarioNav): ?>
        <form class="nav-sesion" method="post" action="index.php?controller=auth&amp;action=logout">
            <?= csrfCampo() ?>
            <span><?= h($usuarioNav['nombre']) ?> (<?= h($usuarioNav['rol']) ?>)</span>
            <button type="submit">Salir</button>
        </form>
    <?php endif; ?>
</nav>
