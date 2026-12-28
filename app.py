from flask import Flask, render_template, request, redirect, url_for, Response
import sqlite3
import csv
import io
from datetime import datetime, date

app = Flask(__name__)
DB_NAME = "database.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            correo TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS polizas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            numero_poliza TEXT NOT NULL,
            aseguradora TEXT NOT NULL,
            ramo TEXT NOT NULL,
            valor REAL NOT NULL,
            fecha_inicio TEXT NOT NULL,
            fecha_vencimiento TEXT NOT NULL,
            FOREIGN KEY (cliente_id) REFERENCES clientes (id)
        )
    """)

    conn.commit()
    conn.close()

def calcular_estado(fecha_vencimiento_str):
    hoy = date.today()
    vencimiento = datetime.strptime(fecha_vencimiento_str, "%Y-%m-%d").date()
    dias_restantes = (vencimiento - hoy).days

    if dias_restantes < 0:
        return dias_restantes, "Vencida", "danger"
    elif dias_restantes <= 30:
        return dias_restantes, "Próxima a vencer", "warning"
    else:
        return dias_restantes, "Vigente", "success"

def sumar_un_anio(fecha_str):
    fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    try:
        nueva = fecha.replace(year=fecha.year + 1)
    except ValueError:
        # Si es 29 de febrero, pasa a 28 de febrero del año siguiente
        nueva = fecha.replace(year=fecha.year + 1, day=28)
    return nueva.strftime("%Y-%m-%d")

@app.route("/")
def inicio():
    return redirect(url_for("clientes"))

@app.route("/clientes", methods=["GET", "POST"])
def clientes():
    conn = get_db()
    if request.method == "POST":
        nombre = request.form["nombre"]
        telefono = request.form.get("telefono", "")
        correo = request.form.get("correo", "")
        conn.execute(
            "INSERT INTO clientes (nombre, telefono, correo) VALUES (?, ?, ?)",
            (nombre, telefono, correo)
        )
        conn.commit()
        return redirect(url_for("clientes"))

    lista_clientes = conn.execute("SELECT * FROM clientes ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("clientes.html", clientes=lista_clientes)

@app.route("/polizas", methods=["GET", "POST"])
def polizas():
    conn = get_db()

    if request.method == "POST":
        cliente_id = request.form["cliente_id"]
        numero_poliza = request.form["numero_poliza"]
        aseguradora = request.form["aseguradora"]
        ramo = request.form["ramo"]
        valor = float(request.form["valor"])
        fecha_inicio = request.form["fecha_inicio"]
        fecha_vencimiento = request.form["fecha_vencimiento"]

        conn.execute("""
            INSERT INTO polizas (cliente_id, numero_poliza, aseguradora, ramo, valor, fecha_inicio, fecha_vencimiento)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (cliente_id, numero_poliza, aseguradora, ramo, valor, fecha_inicio, fecha_vencimiento))
        conn.commit()
        return redirect(url_for("polizas"))

    lista_clientes = conn.execute("SELECT id, nombre FROM clientes ORDER BY nombre ASC").fetchall()

    filas_polizas = conn.execute("""
        SELECT p.*, c.nombre AS cliente_nombre
        FROM polizas p
        JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.fecha_vencimiento ASC
    """).fetchall()
    conn.close()

    polizas_con_alerta = []
    resumen = {"vencidas": 0, "por_vencer": 0, "vigentes": 0}

    for p in filas_polizas:
        dias_restantes, estado, color = calcular_estado(p["fecha_vencimiento"])
        if color == "danger":
            resumen["vencidas"] += 1
        elif color == "warning":
            resumen["por_vencer"] += 1
        else:
            resumen["vigentes"] += 1

        polizas_con_alerta.append({
            **dict(p),
            "dias_restantes": dias_restantes,
            "estado": estado,
            "color": color
        })

    return render_template(
        "polizas.html",
        clientes=lista_clientes,
        polizas=polizas_con_alerta,
        resumen=resumen
    )

@app.route("/polizas/editar/<int:poliza_id>", methods=["GET", "POST"])
def editar_poliza(poliza_id):
    conn = get_db()

    if request.method == "POST":
        cliente_id = request.form["cliente_id"]
        numero_poliza = request.form["numero_poliza"]
        aseguradora = request.form["aseguradora"]
        ramo = request.form["ramo"]
        valor = float(request.form["valor"])
        fecha_inicio = request.form["fecha_inicio"]
        fecha_vencimiento = request.form["fecha_vencimiento"]

        conn.execute("""
            UPDATE polizas
            SET cliente_id = ?, numero_poliza = ?, aseguradora = ?, ramo = ?, valor = ?, fecha_inicio = ?, fecha_vencimiento = ?
            WHERE id = ?
        """, (cliente_id, numero_poliza, aseguradora, ramo, valor, fecha_inicio, fecha_vencimiento, poliza_id))
        conn.commit()
        conn.close()
        return redirect(url_for("polizas"))

    poliza = conn.execute("SELECT * FROM polizas WHERE id = ?", (poliza_id,)).fetchone()
    lista_clientes = conn.execute("SELECT id, nombre FROM clientes ORDER BY nombre ASC").fetchall()
    conn.close()

    if poliza is None:
        return redirect(url_for("polizas"))

    return render_template("editar_poliza.html", poliza=poliza, clientes=lista_clientes)

@app.route("/polizas/renovar/<int:poliza_id>", methods=["POST"])
def renovar_poliza(poliza_id):
    conn = get_db()
    poliza = conn.execute("SELECT fecha_inicio, fecha_vencimiento FROM polizas WHERE id = ?", (poliza_id,)).fetchone()

    if poliza:
        nueva_inicio = sumar_un_anio(poliza["fecha_inicio"])
        nueva_vencimiento = sumar_un_anio(poliza["fecha_vencimiento"])
        conn.execute("""
            UPDATE polizas
            SET fecha_inicio = ?, fecha_vencimiento = ?
            WHERE id = ?
        """, (nueva_inicio, nueva_vencimiento, poliza_id))
        conn.commit()

    conn.close()
    return redirect(url_for("polizas"))

@app.route("/polizas/exportar")
def exportar_polizas():
    conn = get_db()
    filas = conn.execute("""
        SELECT p.*, c.nombre AS cliente_nombre
        FROM polizas p
        JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.fecha_vencimiento ASC
    """).fetchall()
    conn.close()

    output = io.StringIO()
    # BOM UTF-8 para que Excel muestre correctamente tildes y ñ
    output.write("\ufeff")
    writer = csv.writer(output, delimiter=";")

    writer.writerow([
        "Cliente", "N° Póliza", "Aseguradora", "Ramo",
        "Valor", "Fecha Inicio", "Fecha Vencimiento", "Estado", "Días Restantes"
    ])

    for p in filas:
        dias_restantes, estado, _ = calcular_estado(p["fecha_vencimiento"])
        writer.writerow([
            p["cliente_nombre"],
            p["numero_poliza"],
            p["aseguradora"],
            p["ramo"],
            p["valor"],
            p["fecha_inicio"],
            p["fecha_vencimiento"],
            estado,
            dias_restantes
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=reporte_polizas.csv"}
    )

@app.route("/polizas/eliminar/<int:poliza_id>", methods=["POST"])
def eliminar_poliza(poliza_id):
    conn = get_db()
    conn.execute("DELETE FROM polizas WHERE id = ?", (poliza_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("polizas"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
