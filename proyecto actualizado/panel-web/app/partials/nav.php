
<?php $usuarioNav = usuarioActual(); ?>

<nav class="nav">

    <strong>Pase Inteligente Escolar</strong>

    <a href="index.php?controller=dashboard&action=index">
        Dashboard
    </a>

    <a href="index.php?controller=tutor&action=index">
        Tutores
    </a>

    <a href="index.php?controller=bitacora&action=index">
        Bitácora
    </a>

    <?php if (($usuarioNav['rol'] ?? '') === 'admin'): ?>

        <a href="index.php?controller=profesor&action=index">
            Profesores
        </a>

        <a href="index.php?controller=aula&action=index">
            Aulas
        </a>

        <a href="index.php?controller=notificacion&action=index">
            Notificaciones
        </a>

    <?php endif; ?>


    <?php if ($usuarioNav): ?>

        <form method="post"
              action="index.php?controller=auth&action=logout"
              style="display:inline; margin-left:auto;">

            <?= csrfCampo() ?>

            <span>

                <?= h($usuarioNav['nombre']) ?>

                (<?= h($usuarioNav['rol']) ?>)

            </span>

            <button type="submit">
                Salir
            </button>

        </form>

    <?php endif; ?>

</nav>
