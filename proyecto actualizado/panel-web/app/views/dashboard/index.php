<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Dashboard | Pase Inteligente Escolar</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="https://cdn.datatables.net/1.13.8/css/dataTables.bootstrap5.min.css">
    <link rel="stylesheet" href="https://cdn.datatables.net/buttons/2.4.2/css/buttons.bootstrap5.min.css">
    <link rel="stylesheet" href="estilos.css">
</head>
<body>
<?php require __DIR__ . '/../../partials/nav.php'; ?>

<main class="contenedor contenedor-amplio">
    <h1 class="h3 fw-bold">Panel de control</h1>
    <p>Los avisos de llegada requieren que el personal compruebe la identidad y la autorización de recogida de forma presencial.</p>

    <section class="tarjetas tarjetas-panel" aria-label="Resumen de hoy">
        <div class="tarjeta">
            <span>Avisos de llegada hoy</span>
            <strong class="numero texto-aviso"><?= $totales['aviso'] ?></strong>
        </div>
        <div class="tarjeta">
            <span>Autorizaciones registradas hoy</span>
            <strong class="numero texto-autorizacion"><?= $totales['autorizacion'] ?></strong>
        </div>
        <div class="tarjeta">
            <span>Intentos no autorizados hoy</span>
            <strong class="numero texto-no-autorizado"><?= $totales['no_autorizado'] ?></strong>
        </div>
    </section>

    <section class="card border-0 shadow-sm">
        <div class="card-header bg-white d-flex align-items-center justify-content-between flex-wrap gap-2 py-3">
            <h2 class="h5 mb-0">Eventos recientes</h2>
            <div class="d-flex flex-wrap gap-2">
                <a class="btn btn-sm btn-outline-primary" href="index.php?controller=bitacora&amp;action=index">Abrir bitácora</a>
                <a class="btn btn-sm btn-success" href="index.php?controller=tutor&amp;action=index">Registrar tutor</a>
            </div>
        </div>
        <div class="card-body">
            <p class="small text-body-secondary">Se muestran hasta 200 eventos recientes.</p>
            <?php if ($registros): ?>
                <?php require __DIR__ . '/../../partials/tabla-bitacora.php'; ?>
            <?php else: ?>
                <p class="mb-0">Aún no hay eventos registrados.</p>
            <?php endif; ?>
        </div>
    </section>
</main>

<?php if ($registros): ?>
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.datatables.net/1.13.8/js/jquery.dataTables.min.js"></script>
<script src="https://cdn.datatables.net/1.13.8/js/dataTables.bootstrap5.min.js"></script>
<script src="https://cdn.datatables.net/buttons/2.4.2/js/dataTables.buttons.min.js"></script>
<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.bootstrap5.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdfmake/0.2.7/pdfmake.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdfmake/0.2.7/vfs_fonts.js"></script>
<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.html5.min.js"></script>
<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.print.min.js"></script>
<script>
    if (window.jQuery && jQuery.fn.dataTable) {
        jQuery('#tablaBitacora').DataTable({
            language: {
                info: 'Mostrando _START_ a _END_ de _TOTAL_ eventos',
                infoEmpty: 'Sin eventos',
                infoFiltered: '(filtrado de _MAX_ eventos)',
                search: 'Buscar',
                zeroRecords: 'No se encontraron eventos',
                paginate: { previous: 'Anterior', next: 'Siguiente' }
            },
            order: [[1, 'desc'], [0, 'desc']],
            dom: '<"controles-tabla"Bf>rtip',
            buttons: {
                dom: { button: { className: 'btn btn-sm' } },
                buttons: [
                    { extend: 'excelHtml5', className: 'btn-outline-success', text: 'Excel', title: 'Bitácora de eventos' },
                    { extend: 'pdfHtml5', className: 'btn-outline-danger', text: 'PDF', title: 'Bitácora de eventos', orientation: 'landscape' },
                    { extend: 'print', className: 'btn-outline-secondary', text: 'Imprimir', title: 'Bitácora de eventos' }
                ]
            }
        });
    }
</script>
<?php endif; ?>
</body>
</html>
