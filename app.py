<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>CRM Pólizas - Gestión y Alertas</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f4f6f9;
            margin: 0;
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 1100px;
            margin: auto;
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }
        nav {
            margin-bottom: 20px;
            padding-bottom: 12px;
            border-bottom: 2px solid #e9ecef;
        }
        nav a {
            text-decoration: none;
            margin-right: 15px;
            font-weight: bold;
            color: #0d6efd;
        }
        nav a.activo {
            color: #198754;
        }
        .alertas {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
        }
        .card {
            flex: 1;
            padding: 15px;
            border-radius: 8px;
            color: white;
            text-align: center;
        }
        .danger { background-color: #dc3545; }
        .warning { background-color: #ffc107; color: #212529; }
        .success { background-color: #198754; }
        form.registro {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 12px;
            margin-bottom: 25px;
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
        }
        input, select, button {
            padding: 9px;
            border: 1px solid #ced4da;
            border-radius: 5px;
            font-size: 14px;
        }
        button {
            background-color: #0d6efd;
            color: white;
            border: none;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { background-color: #0b5ed7; }
        .btn-eliminar {
            background-color: #dc3545;
            padding: 5px 10px;
            font-size: 12px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 10px;
            border-bottom: 1px solid #dee2e6;
            text-align: left;
            font-size: 14px;
        }
        th {
            background-color: #e9ecef;
        }
        .badge {
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            display: inline-block;
        }
    </style>
</head>
<body>
    <div class="container">
        <nav>
            <a href="/clientes">Clientes</a>
            <a href="/polizas" class="activo">Pólizas y Alertas</a>
        </nav>

        <h1>Gestión de Pólizas</h1>

        <div class="alertas">
            <div class="card danger">
                <h2>{{ resumen.vencidas }}</h2>
                <p>Vencidas</p>
            </div>
            <div class="card warning">
                <h2>{{ resumen.por_vencer }}</h2>
                <p>Próximas a vencer (≤ 30 días)</p>
            </div>
            <div class="card success">
                <h2>{{ resumen.vigentes }}</h2>
                <p>Vigentes</p>
            </div>
        </div>

        <h3>Registrar Nueva Póliza</h3>
        <form class="registro" method="POST" action="/polizas">
            <select name="cliente_id" required>
                <option value="">Selecciona un cliente...</option>
                {% for c in clientes %}
                <option value="{{ c.id }}">{{ c.nombre }}</option>
                {% endfor %}
            </select>
            <input type="text" name="numero_poliza" placeholder="N° Póliza" required>
            <input type="text" name="aseguradora" placeholder="Aseguradora (Ej: SURA, Bolívar)" required>
            <select name="ramo" required>
                <option value="">Ramo...</option>
                <option value="Salud">Salud / Medicina Prepagada</option>
                <option value="Autos">Autos</option>
                <option value="Vida">Vida</option>
                <option value="Hogar">Hogar / Todo Riesgo</option>
                <option value="Otro">Otro</option>
            </select>
            <input type="number" step="0.01" name="valor" placeholder="Valor ($)" required>
            <input type="date" name="fecha_inicio" title="Fecha de inicio" required>
            <input type="date" name="fecha_vencimiento" title="Fecha de vencimiento" required>
            <button type="submit">Guardar Póliza</button>
        </form>

        <h3>Listado de Pólizas</h3>
        <table>
            <thead>
                <tr>
                    <th>Cliente</th>
                    <th>N° Póliza</th>
                    <th>Aseguradora</th>
                    <th>Ramo</th>
                    <th>Valor</th>
                    <th>Vencimiento</th>
                    <th>Estado / Alerta</th>
                    <th>Acción</th>
                </tr>
            </thead>
            <tbody>
                {% for p in polizas %}
                <tr>
                    <td>{{ p.cliente_nombre }}</td>
                    <td>{{ p.numero_poliza }}</td>
                    <td>{{ p.aseguradora }}</td>
                    <td>{{ p.ramo }}</td>
                    <td>${{ "{:,.0f}".format(p.valor) }}</td>
                    <td>{{ p.fecha_vencimiento }}</td>
                    <td>
                        <span class="badge {{ p.color }}">
                            {{ p.estado }}
                            {% if p.dias_restantes < 0 %}
                                (hace {{ p.dias_restantes | abs }} días)
                            {% elif p.dias_restantes == 0 %}
                                (hoy)
                            {% else %}
                                ({{ p.dias_restantes }} días)
                            {% endif %}
                        </span>
                    </td>
                    <td>
                        <form method="POST" action="/polizas/eliminar/{{ p.id }}">
                            <button type="submit" class="btn-eliminar">Eliminar</button>
                        </form>
                    </td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="8" style="text-align:center;">No hay pólizas registradas todavía.</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
