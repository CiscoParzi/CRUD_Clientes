import re
from datetime import date, datetime

from database import Database
from vista import Vista

CORREO_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}")
TELEFONO_RE = re.compile(r"\+?[\d\s\-()]+")

# Campos en los que busca el cuadro de búsqueda
CAMPOS_BUSQUEDA = ("nombre", "telefono", "correo", "empresa", "cargo")


class Controlador:

    def __init__(self):
        self.db = Database()
        self.clientes = []            # lista de diccionarios
        self.clientes_por_id = {}     # iid (str) -> diccionario
        self.orden = ("nombre", False)  # (columna, descendente)

        self.vista = Vista(self)
        self.vista.mostrar_orden(*self.orden)
        self.cargar_clientes()

    def iniciar(self):
        self.vista.mainloop()

    def cerrar(self):
        self.db.cerrar_conexion()
        self.vista.destroy()

    # ------------------------------------------------------------------
    # Datos y tabla
    # ------------------------------------------------------------------

    def cargar_clientes(self, seleccionado=None):
        self.clientes = [
            {clave: ("" if valor is None else valor) for clave, valor in fila.items()}
            for fila in self.db.listar_clientes()
        ]
        self.clientes_por_id = {str(c["id"]): c for c in self.clientes}
        self.refrescar_tabla(seleccionado)

    def refrescar_tabla(self, seleccionado=None):
        if seleccionado is None:
            seleccionado = self.vista.seleccion()

        consulta = self.vista.texto_busqueda()
        minusculas = consulta.lower()

        filas = [
            c for c in self.clientes
            if not minusculas
            or any(minusculas in str(c[campo]).lower() for campo in CAMPOS_BUSQUEDA)
        ]

        columna, descendente = self.orden
        filas.sort(
            key=lambda c: c[columna] if columna == "id" else str(c[columna]).lower(),
            reverse=descendente,
        )

        self.vista.mostrar_clientes(filas, len(self.clientes), consulta, seleccionado)

    def ordenar_por(self, columna):
        actual, descendente = self.orden
        self.orden = (columna, not descendente if columna == actual else False)
        self.vista.mostrar_orden(*self.orden)
        self.refrescar_tabla()

    def al_buscar(self):
        self.refrescar_tabla()

    # ------------------------------------------------------------------
    # Validación
    # ------------------------------------------------------------------

    @staticmethod
    def _normalizar(datos):
        datos = dict(datos)

        # DUI: acepta 9 dígitos con o sin guion y lo guarda como 00000000-0
        digitos = re.sub(r"\D", "", datos["dui"])
        if len(digitos) == 9:
            datos["dui"] = f"{digitos[:8]}-{digitos[8]}"

        return datos

    @staticmethod
    def _validar(datos):
        """Devuelve un dict {campo: mensaje} con los errores encontrados."""
        errores = {}

        nombre = datos["nombre"]
        if not nombre:
            errores["nombre"] = "El nombre es obligatorio."
        elif len(nombre) < 2:
            errores["nombre"] = "Usa al menos 2 caracteres."

        telefono = datos["telefono"]
        if telefono:
            digitos = len(re.sub(r"\D", "", telefono))
            if not TELEFONO_RE.fullmatch(telefono) or not 7 <= digitos <= 15:
                errores["telefono"] = "Ingresa entre 7 y 15 dígitos."

        if datos["correo"] and not CORREO_RE.fullmatch(datos["correo"]):
            errores["correo"] = "Formato no válido (nombre@correo.com)."

        if datos["dui"] and not re.fullmatch(r"\d{8}-\d", datos["dui"]):
            errores["dui"] = "Debe tener 9 dígitos (00000000-0)."

        fecha = datos["fecha_nacimiento"]
        if fecha:
            try:
                nacimiento = datetime.strptime(fecha, "%Y-%m-%d").date()
            except ValueError:
                errores["fecha_nacimiento"] = "Elige día, mes y año válidos."
            else:
                if nacimiento > date.today():
                    errores["fecha_nacimiento"] = "No puede ser una fecha futura."

        if len(datos["notas"]) > 500:
            errores["notas"] = "Máximo 500 caracteres."

        return errores

    # ------------------------------------------------------------------
    # Acciones (CRUD)
    # ------------------------------------------------------------------

    def nuevo_cliente(self):
        self.vista.abrir_formulario(
            None, lambda datos: self.guardar(datos, None))

    def editar_cliente(self):
        iid = self.vista.seleccion()
        if iid is None:
            return

        cliente = self.clientes_por_id[iid]
        self.vista.abrir_formulario(
            cliente, lambda datos: self.guardar(datos, cliente["id"]))

    # CREATE / UPDATE
    def guardar(self, datos, cliente_id):
        """Valida y guarda. Devuelve None si salió bien, o un dict de errores."""
        datos = self._normalizar(datos)

        errores = self._validar(datos)
        if errores:
            return errores

        nuevo = cliente_id is None
        try:
            if nuevo:
                cliente_id = self.db.agregar_cliente(datos)
                mensaje = f"✓ Cliente «{datos['nombre']}» agregado."
            else:
                self.db.editar_cliente(cliente_id, datos)
                mensaje = f"✓ Cliente «{datos['nombre']}» actualizado."
        except Exception as error:
            self.vista.mostrar_error(
                "No se pudo guardar",
                f"Ocurrió un error al guardar en la base de datos:\n\n{error}",
            )
            return {}  # el formulario se mantiene abierto

        if nuevo:
            # Si hay un filtro activo, se quita para que el cliente nuevo sea visible
            self.vista.limpiar_busqueda()

        self.cargar_clientes(seleccionado=str(cliente_id))
        self.vista.avisar(mensaje)
        return None

    # DELETE
    def eliminar_cliente(self):
        iid = self.vista.seleccion()
        if iid is None:
            return

        cliente = self.clientes_por_id[iid]

        if not self.vista.confirmar_eliminar(cliente["nombre"]):
            return

        try:
            self.db.eliminar_cliente(cliente["id"])
        except Exception as error:
            self.vista.mostrar_error(
                "No se pudo eliminar",
                f"Ocurrió un error al eliminar el cliente:\n\n{error}",
            )
            return

        self.cargar_clientes()
        self.vista.avisar(f"✓ Cliente «{cliente['nombre']}» eliminado.")


if __name__ == "__main__":
    Controlador().iniciar()
