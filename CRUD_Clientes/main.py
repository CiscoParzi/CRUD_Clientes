import re
from database import Database
from vista import COLUMNAS, Vista

CORREO_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}")
TELEFONO_RE = re.compile(r"\+?[\d\s\-()]+")


class Controlador:

    def __init__(self):
        self.db = Database()
        self.clientes = []            # lista de tuplas (id, nombre, telefono, correo)
        self.clientes_por_id = {}     # iid (str) -> tupla
        self.cliente_actual = None    # iid del cliente en edición (None = nuevo)
        self.orden = ("nombre", False)  # (columna, descendente)

        self.vista = Vista(self)
        self.vista.mostrar_orden(*self.orden)

        self.cargar_clientes()
        self.vista.enfocar_nombre()

    def iniciar(self):
        self.vista.mainloop()

    def cerrar(self):
        self.db.cerrar_conexion()
        self.vista.destroy()

    # ------------------------------------------------------------------
    # Datos y tabla
    # ------------------------------------------------------------------

    def cargar_clientes(self):
        self.clientes = [
            tuple("" if valor is None else valor for valor in fila)
            for fila in self.db.listar_clientes()
        ]
        self.clientes_por_id = {str(c[0]): c for c in self.clientes}
        self.refrescar_tabla()

    def refrescar_tabla(self):
        consulta = self.vista.texto_busqueda()
        minusculas = consulta.lower()

        filas = [
            c for c in self.clientes
            if not minusculas
            or minusculas in " ".join(str(v) for v in c[1:]).lower()
        ]

        columna, descendente = self.orden
        pos = list(COLUMNAS).index(columna)
        filas.sort(
            key=lambda c: c[0] if pos == 0 else str(c[pos]).lower(),
            reverse=descendente,
        )

        self.vista.mostrar_clientes(
            filas, len(self.clientes), consulta, self.cliente_actual)

    def ordenar_por(self, columna):
        actual, descendente = self.orden
        self.orden = (columna, not descendente if columna == actual else False)
        self.vista.mostrar_orden(*self.orden)
        self.refrescar_tabla()

    def al_buscar(self):
        self.refrescar_tabla()

    def al_seleccionar(self, iid):
        if iid is None or iid == self.cliente_actual:
            return

        cliente = self.clientes_por_id.get(iid)
        if cliente is None:
            return

        self.cliente_actual = iid
        self.vista.cargar_formulario(cliente[1], cliente[2], cliente[3])
        self.vista.modo_edicion(True)

    # ------------------------------------------------------------------
    # Acciones (CRUD)
    # ------------------------------------------------------------------

    def limpiar_formulario(self):
        self.vista.vaciar_formulario()
        self.cliente_actual = None
        self.vista.deseleccionar()
        self.vista.modo_edicion(False)
        self.vista.enfocar_nombre()

    def _validar(self, nombre, telefono, correo):
        """Devuelve un dict {campo: mensaje} con los errores encontrados."""
        errores = {}

        if not nombre:
            errores["nombre"] = "El nombre es obligatorio."
        elif len(nombre) < 2:
            errores["nombre"] = "Usa al menos 2 caracteres."

        if telefono:
            digitos = len(re.sub(r"\D", "", telefono))
            if not TELEFONO_RE.fullmatch(telefono) or not 7 <= digitos <= 15:
                errores["telefono"] = "Ingresa entre 7 y 15 dígitos."

        if correo and not CORREO_RE.fullmatch(correo):
            errores["correo"] = "Formato no válido (nombre@correo.com)."

        return errores

    # CREATE / UPDATE
    def guardar(self):
        nombre, telefono, correo = self.vista.datos_formulario()

        errores = self._validar(nombre, telefono, correo)
        if errores:
            self.vista.mostrar_errores(errores)
            return

        try:
            if self.cliente_actual is None:
                self.db.agregar_cliente(nombre, telefono, correo)
                mensaje = f"✓ Cliente «{nombre}» agregado."
            else:
                cliente_id = self.clientes_por_id[self.cliente_actual][0]
                self.db.editar_cliente(cliente_id, nombre, telefono, correo)
                mensaje = f"✓ Cliente «{nombre}» actualizado."
        except Exception as error:
            self.vista.mostrar_error(
                "No se pudo guardar",
                f"Ocurrió un error al guardar en la base de datos:\n\n{error}",
            )
            return

        # Si hay un filtro activo, se quita para que el cliente nuevo sea visible
        self.vista.limpiar_busqueda()
        self.limpiar_formulario()
        self.cargar_clientes()
        self.vista.avisar(mensaje)

    # DELETE
    def eliminar_cliente(self):
        iid = self.vista.seleccion()
        if iid is None:
            return

        cliente = self.clientes_por_id[iid]

        if not self.vista.confirmar_eliminar(cliente[1]):
            return

        try:
            self.db.eliminar_cliente(cliente[0])
        except Exception as error:
            self.vista.mostrar_error(
                "No se pudo eliminar",
                f"Ocurrió un error al eliminar el cliente:\n\n{error}",
            )
            return

        self.limpiar_formulario()
        self.cargar_clientes()
        self.vista.avisar(f"✓ Cliente «{cliente[1]}» eliminado.")


if __name__ == "__main__":
    Controlador().iniciar()
