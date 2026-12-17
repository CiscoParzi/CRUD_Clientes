
import sqlite3

class Database:

    def __init__(self):
        self.conexion = sqlite3.connect("clientes.db")
        self.cursor = self.conexion.cursor()
        self.crear_tabla()

    def crear_tabla(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                telefono TEXT,
                correo TEXT
            )
        """)
        self.conexion.commit()

    # CREATE
    def agregar_cliente(self, nombre, telefono, correo):
        self.cursor.execute("""
            INSERT INTO clientes (nombre, telefono, correo)
            VALUES (?, ?, ?)
        """, (nombre, telefono, correo))
        self.conexion.commit()

    # READ
    def listar_clientes(self):
        self.cursor.execute("""
            SELECT * FROM clientes ORDER BY id DESC
        """)
        return self.cursor.fetchall()

    # UPDATE
    def editar_cliente(self, cliente_id, nombre, telefono, correo):
        self.cursor.execute("""
            UPDATE clientes
            SET nombre = ?, telefono = ?, correo = ?
            WHERE id = ?
        """, (nombre, telefono, correo, cliente_id))
        self.conexion.commit()

    # DELETE
    def eliminar_cliente(self, cliente_id):
        self.cursor.execute("""
            DELETE FROM clientes WHERE id = ?
        """, (cliente_id,))
        self.conexion.commit()

    def cerrar_conexion(self):
        self.conexion.close()
