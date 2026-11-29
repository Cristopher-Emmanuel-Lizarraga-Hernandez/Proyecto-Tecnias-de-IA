<?php
$eventos = [
    'aviso' => 'Aviso de llegada',
    'autorizacion' => 'Autorización registrada',
    'no_autorizado' => 'Intento no autorizado',
];
?>

<div class="tabla-desplazable">
    <table id="tablaBitacora" class="tabla tabla-eventos">
        <thead>
            <tr>
                <th scope="col">ID</th>
                <th scope="col">Fecha y hora</th>
                <th scope="col">Alumno</th>
                <th scope="col">Grupo</th>
                <th scope="col">Tutor</th>
                <th scope="col">Distancia LBPH</th>
                <th scope="col">Tipo de evento</th>
            </tr>
        </thead>
        <tbody>
            <?php foreach ($registros as $registro): ?>
                <?php $tipo = $registro['tipo_evento']; ?>
                <tr>
                    <td><?= (int) $registro['id'] ?></td>
                    <td><?= h($registro['fecha_hora']) ?></td>
                    <td><?= h($registro['alumno'] ?? '—') ?></td>
                    <td><?= h($registro['grupo'] ?? '—') ?></td>
                    <td><?= h($registro['tutor'] ?? '—') ?></td>
                    <td>
                        <?= $registro['confianza'] === null
                            ? '—'
                            : number_format((float) $registro['confianza'], 2, '.', '') ?>
                    </td>
                    <td><span class="evento evento-<?= h($tipo) ?>"><?= h($eventos[$tipo]) ?></span></td>
                </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</div>
