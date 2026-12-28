from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def obtener_conexion():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def iniciar_bd():
    conn = obtener_conexion()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            documento TEXT NOT NULL,
            telefono TEXT,
            correo TEXT
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS polizas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            aseguradora TEXT NOT NULL,
            ramo TEXT NOT NULL,
            fecha_vencimiento TEXT NOT NULL,
            FOREIGN KEY (cliente_id) REFERENCES clientes (id)
        )
    ''')
    conn.commit()
    conn.close()

iniciar_bd()

@app.route('/')
def inicio():
    conn = obtener_conexion()
    clientes = conn.execute('SELECT * FROM clientes').fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

@app.route('/agregar_cliente', methods=['POST'])
def agregar_cliente():
    nombre = request.form['nombre']
    documento = request.form['documento']
    telefono = request.form['telefono']
    correo = request.form['correo']

    conn = obtener_conexion()
    conn.execute(
        'INSERT INTO clientes (nombre, documento, telefono, correo) VALUES (?, ?, ?, ?)',
        (nombre, documento, telefono, correo)
    )
    conn.commit()
    conn.close()

    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(debug=True)