
import sqlite3
from datetime import date

# Ajusta estos dos valores si tu base de datos usa otro archivo o tabla.
RUTA_DB = "clientes.db"
TABLA = "clientes"

# Campos que el usuario llena en el formulario (sin id ni fecha de registro).
CAMPOS = (
    "nombre", "telefono", "correo", "dui", "fecha_nacimiento",
    "empresa", "cargo", "departamento", "municipio", "direccion",
    "estado", "tipo", "notas",
)

# Columnas que se agregan a una tabla antigua que solo tenía las 4 primeras.
COLUMNAS_NUEVAS = {
    "dui": "TEXT",
    "fecha_nacimiento": "TEXT",
    "empresa": "TEXT",
    "cargo": "TEXT",
    "departamento": "TEXT",
    "municipio": "TEXT",
    "direccion": "TEXT",
    "estado": "TEXT DEFAULT 'Activo'",
    "tipo": "TEXT DEFAULT 'Regular'",
    "notas": "TEXT",
    "fecha_registro": "TEXT",
}


class Database:

    def __init__(self, ruta=RUTA_DB):
        self.conexion = sqlite3.connect(ruta)
        self.conexion.row_factory = sqlite3.Row
        self._preparar_tabla()

    def _preparar_tabla(self):
        self.conexion.execute(
            f"""CREATE TABLE IF NOT EXISTS {TABLA} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    telefono TEXT,
                    correo TEXT
                )"""
        )

        existentes = {
            fila["name"]
            for fila in self.conexion.execute(f"PRAGMA table_info({TABLA})")
        }
        for columna, definicion in COLUMNAS_NUEVAS.items():
            if columna not in existentes:
                self.conexion.execute(
                    f"ALTER TABLE {TABLA} ADD COLUMN {columna} {definicion}"
                )

        self.conexion.commit()

  

    def listar_clientes(self):
        """Devuelve una lista de diccionarios, uno por cliente."""
        filas = self.conexion.execute(f"SELECT * FROM {TABLA} ORDER BY id")
        return [dict(fila) for fila in filas]

    def agregar_cliente(self, datos):
        """Inserta un cliente y devuelve su id."""
        columnas = ", ".join(CAMPOS) + ", fecha_registro"
        marcas = ", ".join("?" for _ in range(len(CAMPOS) + 1))
        valores = self._valores(datos) + [date.today().isoformat()]

        cursor = self.conexion.execute(
            f"INSERT INTO {TABLA} ({columnas}) VALUES ({marcas})", valores
        )
        self.conexion.commit()
        return cursor.lastrowid

    def editar_cliente(self, cliente_id, datos):
        asignaciones = ", ".join(f"{campo} = ?" for campo in CAMPOS)
        self.conexion.execute(
            f"UPDATE {TABLA} SET {asignaciones} WHERE id = ?",
            self._valores(datos) + [cliente_id],
        )
        self.conexion.commit()

    def eliminar_cliente(self, cliente_id):
        self.conexion.execute(f"DELETE FROM {TABLA} WHERE id = ?", (cliente_id,))
        self.conexion.commit()

    def cerrar_conexion(self):
        self.conexion.close()

    @staticmethod
    def _valores(datos):
        valores = [datos.get(campo, "") for campo in CAMPOS]
        # Valores por defecto si llegan vacíos
        valores[CAMPOS.index("estado")] = datos.get("estado") or "Activo"
        valores[CAMPOS.index("tipo")] = datos.get("tipo") or "Regular"
        return valores