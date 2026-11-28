
<!DOCTYPE html>
<html lang="es">

<head>

    <meta charset="UTF-8">

    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>Notificaciones | Pase Inteligente Escolar</title>

    <!-- Bootstrap -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
          rel="stylesheet">

    <!-- Font Awesome -->
    <link rel="stylesheet"
          href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">

    <!-- DataTables -->
    <link rel="stylesheet"
          href="https://cdn.datatables.net/1.13.8/css/dataTables.bootstrap5.min.css">

    <link rel="stylesheet"
          href="https://cdn.datatables.net/buttons/2.4.2/css/buttons.bootstrap5.min.css">

    <style>

        body {
            background-color: #f4f6f9;
            font-family: system-ui, sans-serif;
        }

        .nav {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 20px;
            background: #0d6efd;
            color: white;
            padding: 16px 24px;
        }

        .nav a {
            text-decoration: none;
            color: white;
        }

        .nav a:hover {
            opacity: .8;
        }

        .nav button {
            background: transparent;
            color: white;
            border: 1px solid white;
            border-radius: 4px;
            padding: 4px 10px;
        }

        .tarjeta {
            background: white;
            border-radius: 8px;
            padding: 22px;
            box-shadow: 0 2px 5px rgba(0,0,0,.08);
            height: 100%;
        }

        .tarjeta-total {
            border-left: 4px solid #0d6efd;
        }

        .tarjeta-enviadas {
            border-left: 4px solid #198754;
        }

        .tarjeta-pendientes {
            border-left: 4px solid #ffc107;
        }

        .tarjeta-fallidas {
            border-left: 4px solid #dc3545;
        }

        .numero {
            font-size: 30px;
            font-weight: bold;
        }

        .icono-estadistica {
            font-size: 32px;
            opacity: .5;
        }

        .card {
            border: none;
            box-shadow: 0 2px 5px rgba(0,0,0,.08);
        }

        .table {
            font-size: 14px;
            vertical-align: middle;
        }

        .table thead th {
            background: #f1f3f5;
            white-space: nowrap;
        }

        .subtitulo {
            color: #6c757d;
        }

        .dt-buttons {
            margin-bottom: 15px;
        }

    </style>

</head>

<body>

<?php require __DIR__ . '/../../partials/nav.php'; ?>

<main class="container-fluid px-4 py-4">

    <!-- ENCABEZADO -->

    <div class="d-flex justify-content-between
                align-items-center flex-wrap mb-4">

        <div>

            <h2 class="fw-bold mb-1">

                <i class="fa-solid fa-bell text-primary"></i>

                Historial de notificaciones

            </h2>

            <p class="subtitulo mb-0">
                Control de avisos de llegada enviados al personal escolar.
            </p>

        </div>

        <span class="badge bg-secondary">

            <i class="fa-regular fa-calendar"></i>

            <?= date('d/m/Y') ?>

        </span>

    </div>


    <!-- ESTADISTICAS -->

    <div class="row g-3 mb-4">

        <!-- TOTAL -->

        <div class="col-xl-3 col-md-6">

            <div class="tarjeta tarjeta-total">

                <div class="d-flex justify-content-between
                            align-items-center">

                    <div>

                        <div class="text-primary fw-bold">
                            TOTAL DE AVISOS
                        </div>

                        <div class="numero">

                            <?= (int) $estadisticas['total'] ?>

                        </div>

                    </div>

                    <i class="fa-solid fa-envelope
                              icono-estadistica text-primary"></i>

                </div>

            </div>

        </div>


        <!-- ENVIADAS -->

        <div class="col-xl-3 col-md-6">

            <div class="tarjeta tarjeta-enviadas">

                <div class="d-flex justify-content-between
                            align-items-center">

                    <div>

                        <div class="text-success fw-bold">
                            ENVIADAS
                        </div>

                        <div class="numero">

                            <?= (int) $estadisticas['enviadas'] ?>

                        </div>

                    </div>

                    <i class="fa-solid fa-circle-check
                              icono-estadistica text-success"></i>

                </div>

            </div>

        </div>


        <!-- PENDIENTES -->

        <div class="col-xl-3 col-md-6">

            <div class="tarjeta tarjeta-pendientes">

                <div class="d-flex justify-content-between
                            align-items-center">

                    <div>

                        <div class="text-warning fw-bold">
                            PENDIENTES
                        </div>

                        <div class="numero">

                            <?= (int) $estadisticas['pendientes'] ?>

                        </div>

                    </div>

                    <i class="fa-solid fa-clock
                              icono-estadistica text-warning"></i>

                </div>

            </div>

        </div>


        <!-- FALLIDAS -->

        <div class="col-xl-3 col-md-6">

            <div class="tarjeta tarjeta-fallidas">

                <div class="d-flex justify-content-between
                            align-items-center">

                    <div>

                        <div class="text-danger fw-bold">
                            FALLIDAS
                        </div>

                        <div class="numero">

                            <?= (int) $estadisticas['fallidas'] ?>

                        </div>

                    </div>

                    <i class="fa-solid fa-circle-xmark
                              icono-estadistica text-danger"></i>

                </div>

            </div>

        </div>

    </div>


    <!-- TABLA DE NOTIFICACIONES -->

    <div class="card">

        <div class="card-header bg-white py-3">

            <div class="d-flex justify-content-between
                        align-items-center flex-wrap gap-3">

                <strong class="text-primary">

                    <i class="fa-solid fa-list"></i>

                    Registro general de notificaciones

                </strong>

                <a href="index.php?controller=notificacion&action=index"
                   class="btn btn-primary btn-sm">

                    <i class="fa-solid fa-rotate"></i>

                    Actualizar

                </a>

            </div>

        </div>

        <div class="card-body">

            <!-- FILTRO -->

            <div class="row mb-3">

                <div class="col-md-3">

                    <label class="form-label fw-semibold">

                        Filtrar por estado

                    </label>

                    <select id="filtroEstado"
                            class="form-select">

                        <option value="">Todos</option>

                        <option value="Enviada">Enviadas</option>

                        <option value="Pendiente">Pendientes</option>

                        <option value="Fallida">Fallidas</option>

                    </select>

                </div>

            </div>


            <div class="table-responsive">

                <table id="tablaNotificaciones"
                       class="table table-striped table-hover w-100">

                    <thead>

                    <tr>

                        <th>ID</th>

                        <th>Fecha de creación</th>

                        <th>Tutor</th>

                        <th>Alumno</th>

                        <th>Aula</th>

                        <th>Profesor</th>

                        <th>Correo destinatario</th>

                        <th>Asunto</th>

                        <th>Fecha de envío</th>

                        <th>Estado</th>

                    </tr>

                    </thead>

                    <tbody>

                    <?php foreach ($notificaciones as $n): ?>

                        <tr>

                            <td>
                                <?= (int) $n['id'] ?>
                            </td>

                            <td>
                                <?= h($n['fecha_creacion'] ?? '-') ?>
                            </td>

                            <td>
                                <?= h($n['tutor'] ?? '-') ?>
                            </td>

                            <td>
                                <?= h($n['alumno'] ?? '-') ?>
                            </td>

                            <td>

                                <span class="badge bg-secondary">

                                    <?= h($n['aula'] ?? '-') ?>

                                </span>

                            </td>

                            <td>
                                <?= h($n['profesor'] ?? '-') ?>
                            </td>

                            <td>
                                <?= h($n['correo_destino'] ?? '-') ?>
                            </td>

                            <td>
                                <?= h($n['asunto'] ?? '-') ?>
                            </td>

                            <td>
                                <?= h($n['fecha_envio'] ?? 'Sin enviar') ?>
                            </td>

                            <td>

                                <?php if ($n['estado'] === 'enviada'): ?>

                                    <span class="badge bg-success">
                                        Enviada
                                    </span>

                                <?php elseif ($n['estado'] === 'pendiente'): ?>

                                    <span class="badge bg-warning text-dark">
                                        Pendiente
                                    </span>

                                <?php elseif ($n['estado'] === 'fallida'): ?>

                                    <span class="badge bg-danger">
                                        Fallida
                                    </span>

                                <?php else: ?>

                                    <span class="badge bg-secondary">

                                        <?= h($n['estado']) ?>

                                    </span>

                                <?php endif; ?>

                            </td>

                        </tr>

                    <?php endforeach; ?>

                    </tbody>

                </table>

            </div>

        </div>

    </div>


    <!-- INFORMACION -->

    <div class="alert alert-info mt-4">

        <i class="fa-solid fa-circle-info"></i>

        Las notificaciones registran avisos de llegada.
        No representan una autorización ni una confirmación
        de entrega del alumno.

    </div>

</main>


<!-- JQUERY -->

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>

<!-- BOOTSTRAP -->

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>

<!-- DATATABLES -->

<script src="https://cdn.datatables.net/1.13.8/js/jquery.dataTables.min.js"></script>

<script src="https://cdn.datatables.net/1.13.8/js/dataTables.bootstrap5.min.js"></script>

<!-- EXPORTACIONES -->

<script src="https://cdn.datatables.net/buttons/2.4.2/js/dataTables.buttons.min.js"></script>

<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.bootstrap5.min.js"></script>

<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>

<script src="https://cdnjs.cloudflare.com/ajax/libs/pdfmake/0.2.7/pdfmake.min.js"></script>

<script src="https://cdnjs.cloudflare.com/ajax/libs/pdfmake/0.2.7/vfs_fonts.js"></script>

<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.html5.min.js"></script>

<script src="https://cdn.datatables.net/buttons/2.4.2/js/buttons.print.min.js"></script>


<script>

$(document).ready(function () {

    const tabla = $('#tablaNotificaciones').DataTable({

        language: {
            emptyTable: 'No hay notificaciones registradas',
            info: 'Mostrando _START_ a _END_ de _TOTAL_ registros',
            infoEmpty: 'Sin registros',
            infoFiltered: '(filtrado de _MAX_ registros)',
            lengthMenu: 'Mostrar _MENU_ registros',
            search: 'Buscar:',
            zeroRecords: 'No se encontraron resultados',
            paginate: {
                first: 'Primero',
                last: 'Último',
                next: 'Siguiente',
                previous: 'Anterior'
            }
        },

        order: [[0, 'desc']],

        pageLength: 10,

        dom: 'Bfrtip',

        buttons: [

            {
                extend: 'excelHtml5',
                text: '<i class="fa-solid fa-file-excel"></i> Excel',
                className: 'btn btn-outline-success btn-sm',
                title: 'Historial de notificaciones'
            },

            {
                extend: 'pdfHtml5',
                text: '<i class="fa-solid fa-file-pdf"></i> PDF',
                className: 'btn btn-outline-danger btn-sm',
                title: 'Historial de notificaciones',
                orientation: 'landscape',
                pageSize: 'A3',
                customize: function (doc) {
                    doc.defaultStyle.fontSize = 8;
                }
            },

            {
                extend: 'print',
                text: '<i class="fa-solid fa-print"></i> Imprimir',
                className: 'btn btn-outline-secondary btn-sm',
                title: 'Historial de notificaciones'
            }

        ]

    });


    $('#filtroEstado').on('change', function () {

        const estado = $(this).val();

        tabla.column(9)
             .search(estado ? '^' + estado + '$' : '', true, false)
             .draw();

    });

});

</script>

</body>

</html>
