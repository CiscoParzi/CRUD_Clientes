import tkinter as tk
from datetime import date
from tkinter import ttk

from tema import COLOR, FUENTE

DEPARTAMENTOS = [
    "Ahuachapán", "Santa Ana", "Sonsonate", "Chalatenango", "La Libertad",
    "San Salvador", "Cuscatlán", "La Paz", "Cabañas", "San Vicente",
    "Usulután", "San Miguel", "Morazán", "La Unión",
]
ESTADOS = ["Activo", "Inactivo"]
TIPOS = ["Regular", "VIP", "Mayorista"]
MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
    "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]


def formatear_fecha(iso):
    """'2026-12-17' -> '17/12/2026'. Devuelve '' si no hay fecha."""
    try:
        anio, mes, dia = iso.split("-")
        return f"{dia}/{mes}/{anio}"
    except (ValueError, AttributeError):
        return iso or ""


# ---------------------------------------------------------------------------
# Campos
# ---------------------------------------------------------------------------

class _CampoBase(tk.Frame):
    """Etiqueta + contenido + mensaje de error reservado bajo el campo."""

    def __init__(self, padre, etiqueta):
        super().__init__(padre, bg=COLOR["superficie"])

        tk.Label(
            self, text=etiqueta, anchor="w",
            font=(FUENTE, 9, "bold"),
            fg=COLOR["texto"], bg=COLOR["superficie"],
        ).pack(fill="x")

        self.cuerpo = tk.Frame(self, bg=COLOR["superficie"])
        self.cuerpo.pack(fill="both", expand=True, pady=(4, 0))

        # El espacio del error siempre está reservado para que
        # el formulario no "salte" cuando aparece un mensaje.
        self.error = tk.Label(
            self, text="", anchor="w",
            font=(FUENTE, 9),
            fg=COLOR["peligro"], bg=COLOR["superficie"],
        )
        self.error.pack(fill="x", pady=(3, 0))

    def marcar_error(self, mensaje):
        self.error.config(text=mensaje)
        self._pintar_error(True)

    def quitar_error(self):
        self.error.config(text="")
        self._pintar_error(False)

    def _pintar_error(self, hay_error):
        raise NotImplementedError


class Campo(_CampoBase):
    """Entrada de texto de una línea."""

    def __init__(self, padre, etiqueta, al_enviar=None):
        super().__init__(padre, etiqueta)

        self.var = tk.StringVar()
        self.entrada = tk.Entry(
            self.cuerpo, textvariable=self.var,
            width=10, font=(FUENTE, 11), relief="flat",
            bg=COLOR["superficie"], fg=COLOR["texto"],
            insertbackground=COLOR["texto"],
            highlightthickness=1,
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )
        self.entrada.pack(fill="x", ipady=6)

        self.var.trace_add("write", lambda *_: self.quitar_error())
        if al_enviar:
            self.entrada.bind("<Return>", lambda _e: al_enviar())

    def obtener(self):
        return self.var.get().strip()

    def establecer(self, valor):
        self.var.set(valor)

    def limpiar(self):
        self.var.set("")
        self.quitar_error()

    def enfocar(self):
        self.entrada.focus_set()

    def _pintar_error(self, hay_error):
        color = COLOR["peligro"] if hay_error else COLOR["borde_fuerte"]
        foco = COLOR["peligro"] if hay_error else COLOR["primario"]
        self.entrada.config(highlightbackground=color, highlightcolor=foco)


class CampoLista(_CampoBase):
    """Lista desplegable. Con `vacio`, la primera opción significa 'sin valor'."""

    def __init__(self, padre, etiqueta, opciones, vacio=None):
        super().__init__(padre, etiqueta)

        self.vacio = vacio
        self.valores = ([vacio] if vacio else []) + list(opciones)

        self.var = tk.StringVar(value=self.valores[0])
        self.combo = ttk.Combobox(
            self.cuerpo, textvariable=self.var, values=self.valores,
            state="readonly", font=(FUENTE, 10),
        )
        self.combo.pack(fill="x")

        self.combo.bind("<<ComboboxSelected>>", lambda _e: self.combo.selection_clear())
        self.var.trace_add("write", lambda *_: self.quitar_error())

    def obtener(self):
        valor = self.var.get()
        return "" if self.vacio and valor == self.vacio else valor

    def establecer(self, valor):
        self.var.set(valor if valor in self.valores else self.valores[0])

    def limpiar(self):
        self.var.set(self.valores[0])
        self.quitar_error()

    def enfocar(self):
        self.combo.focus_set()

    def _pintar_error(self, hay_error):
        self.combo.configure(style="Error.TCombobox" if hay_error else "TCombobox")


class CampoFecha(_CampoBase):
    """Selector de fecha con tres listas (día, mes, año). Devuelve 'AAAA-MM-DD'."""

    MARCAS = ("Día", "Mes", "Año")

    def __init__(self, padre, etiqueta):
        super().__init__(padre, etiqueta)

        anio_actual = date.today().year
        listas = (
            [str(d) for d in range(1, 32)],
            MESES,
            [str(a) for a in range(anio_actual, anio_actual - 101, -1)],
        )
        anchos = (5, 10, 6)

        self.vars = []
        self.combos = []
        for i, (marca, valores, ancho) in enumerate(zip(self.MARCAS, listas, anchos)):
            var = tk.StringVar(value=marca)
            combo = ttk.Combobox(
                self.cuerpo, textvariable=var, values=[marca] + valores,
                state="readonly", width=ancho, font=(FUENTE, 10),
            )
            combo.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0))
            combo.bind("<<ComboboxSelected>>",
                       lambda _e, c=combo: c.selection_clear())
            var.trace_add("write", lambda *_: self.quitar_error())
            self.cuerpo.columnconfigure(i, weight=ancho)
            self.vars.append(var)
            self.combos.append(combo)

    def obtener(self):
        dia, mes, anio = (var.get() for var in self.vars)
        if (dia, mes, anio) == self.MARCAS:
            return ""

        d = f"{int(dia):02d}" if dia != "Día" else "00"
        m = f"{MESES.index(mes) + 1:02d}" if mes != "Mes" else "00"
        a = anio if anio != "Año" else "0000"
        return f"{a}-{m}-{d}"

    def establecer(self, iso):
        try:
            anio, mes, dia = iso.split("-")
            self.vars[0].set(str(int(dia)))
            self.vars[1].set(MESES[int(mes) - 1])
            self.vars[2].set(anio)
        except (ValueError, IndexError, AttributeError):
            self.limpiar()

    def limpiar(self):
        for var, marca in zip(self.vars, self.MARCAS):
            var.set(marca)
        self.quitar_error()

    def enfocar(self):
        self.combos[0].focus_set()

    def _pintar_error(self, hay_error):
        estilo = "Error.TCombobox" if hay_error else "TCombobox"
        for combo in self.combos:
            combo.configure(style=estilo)


class CampoNotas(_CampoBase):
    """Cuadro de texto de varias líneas."""

    def __init__(self, padre, etiqueta):
        super().__init__(padre, etiqueta)

        self.texto = tk.Text(
            self.cuerpo, width=10, height=4, wrap="word",
            font=(FUENTE, 10), relief="flat", padx=8, pady=6,
            bg=COLOR["superficie"], fg=COLOR["texto"],
            insertbackground=COLOR["texto"],
            highlightthickness=1,
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )
        self.texto.pack(fill="both", expand=True)

        self.texto.bind("<KeyRelease>", lambda _e: self.quitar_error())
        # Tab pasa al siguiente campo en lugar de insertar una tabulación
        self.texto.bind("<Tab>", lambda e: (e.widget.tk_focusNext().focus_set(), "break")[1])

    def obtener(self):
        return self.texto.get("1.0", "end-1c").strip()

    def establecer(self, valor):
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", valor)

    def limpiar(self):
        self.texto.delete("1.0", "end")
        self.quitar_error()

    def enfocar(self):
        self.texto.focus_set()

    def _pintar_error(self, hay_error):
        color = COLOR["peligro"] if hay_error else COLOR["borde_fuerte"]
        foco = COLOR["peligro"] if hay_error else COLOR["primario"]
        self.texto.config(highlightbackground=color, highlightcolor=foco)


# ---------------------------------------------------------------------------
# Ventana del formulario
# ---------------------------------------------------------------------------

class FormularioCliente(tk.Toplevel):
    """Ventana modal para crear o editar un cliente.

    cliente:    diccionario con los datos actuales, o None si es nuevo.
    al_guardar: función(datos) -> None si se guardó, o dict de errores.
    """

    def __init__(self, padre, cliente, al_guardar):
        super().__init__(padre, bg=COLOR["superficie"])

        self.al_guardar = al_guardar
        editando = cliente is not None

        self.title("Editar cliente" if editando else "Nuevo cliente")
        self.resizable(False, False)
        self.transient(padre)

        self._construir_encabezado(editando)
        self._construir_pie(cliente, editando)
        self._construir_campos()

        if editando:
            for clave, campo in self.campos.items():
                campo.establecer(cliente.get(clave, ""))

        self.bind("<Escape>", lambda _e: self.destroy())

        self._centrar(padre)
        self._hacer_modal()
        self.campos["nombre"].enfocar()

    # ------------------------------------------------------------------

    def _construir_encabezado(self, editando):
        encabezado = tk.Frame(self, bg=COLOR["superficie"])
        encabezado.pack(side="top", fill="x", padx=28, pady=(20, 14))

        tk.Label(
            encabezado, anchor="w",
            text="Editar cliente" if editando else "Nuevo cliente",
            font=(FUENTE, 15, "bold"), fg=COLOR["tinta"], bg=COLOR["superficie"],
        ).pack(fill="x")
        tk.Label(
            encabezado, anchor="w", text="Solo el nombre es obligatorio.",
            font=(FUENTE, 9), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        ).pack(fill="x", pady=(2, 0))

    def _construir_pie(self, cliente, editando):
        pie = tk.Frame(self, bg=COLOR["lienzo"])
        pie.pack(side="bottom", fill="x")
        tk.Frame(pie, height=1, bg=COLOR["borde"]).pack(fill="x")

        interior = tk.Frame(pie, bg=COLOR["lienzo"])
        interior.pack(fill="x", padx=28, pady=14)

        if editando and cliente.get("fecha_registro"):
            tk.Label(
                interior, anchor="w",
                text=f"Registrado el {formatear_fecha(cliente['fecha_registro'])}",
                font=(FUENTE, 9), fg=COLOR["texto_suave"], bg=COLOR["lienzo"],
            ).pack(side="left")

        ttk.Button(
            interior, text="Guardar cambios" if editando else "Agregar cliente",
            style="Primario.TButton", cursor="hand2", command=self.guardar,
        ).pack(side="right")
        ttk.Button(
            interior, text="Cancelar", style="Secundario.TButton",
            cursor="hand2", command=self.destroy,
        ).pack(side="right", padx=(0, 10))

    def _construir_campos(self):
        cuerpo = tk.Frame(self, bg=COLOR["superficie"])
        cuerpo.pack(side="top", fill="both", expand=True, padx=28, pady=(0, 6))
        cuerpo.rowconfigure(0, weight=1)
        for i in range(3):
            cuerpo.columnconfigure(i, weight=1, uniform="columna", minsize=270)

        personales = self._columna(cuerpo, 0, "Datos personales")
        trabajo = self._columna(cuerpo, 1, "Trabajo y ubicación")
        gestion = self._columna(cuerpo, 2, "Gestión")

        guardar = self.guardar
        self.campos = {}

        def agregar(columna, clave, campo, expandir=False):
            if expandir:
                campo.pack(fill="both", expand=True, pady=(0, 4))
            else:
                campo.pack(fill="x", pady=(0, 4))
            self.campos[clave] = campo

        agregar(personales, "nombre", Campo(personales, "Nombre", guardar))
        agregar(personales, "telefono", Campo(personales, "Teléfono", guardar))
        agregar(personales, "correo", Campo(personales, "Correo electrónico", guardar))
        agregar(personales, "dui", Campo(personales, "DUI (00000000-0)", guardar))
        agregar(personales, "fecha_nacimiento",
                CampoFecha(personales, "Fecha de nacimiento"))

        agregar(trabajo, "empresa", Campo(trabajo, "Empresa", guardar))
        agregar(trabajo, "cargo", Campo(trabajo, "Cargo", guardar))
        agregar(trabajo, "departamento",
                CampoLista(trabajo, "Departamento", DEPARTAMENTOS, vacio="Sin especificar"))
        agregar(trabajo, "municipio", Campo(trabajo, "Municipio", guardar))
        agregar(trabajo, "direccion", Campo(trabajo, "Dirección", guardar))

        agregar(gestion, "estado", CampoLista(gestion, "Estado", ESTADOS))
        agregar(gestion, "tipo", CampoLista(gestion, "Tipo de cliente", TIPOS))
        agregar(gestion, "notas", CampoNotas(gestion, "Notas"), expandir=True)

    def _columna(self, padre, indice, titulo):
        columna = tk.Frame(padre, bg=COLOR["superficie"])
        columna.grid(
            row=0, column=indice, sticky="nsew",
            padx={0: (0, 16), 1: (8, 8), 2: (16, 0)}[indice],
        )
        tk.Label(
            columna, text=titulo, anchor="w",
            font=(FUENTE, 10, "bold"), fg=COLOR["tinta"], bg=COLOR["superficie"],
        ).pack(fill="x")
        tk.Frame(columna, height=1, bg=COLOR["borde"]).pack(fill="x", pady=(6, 12))
        return columna

    # ------------------------------------------------------------------

    def guardar(self):
        for campo in self.campos.values():
            campo.quitar_error()

        datos = {clave: campo.obtener() for clave, campo in self.campos.items()}
        resultado = self.al_guardar(datos)

        if resultado is None:
            self.destroy()
        else:
            self.mostrar_errores(resultado)

    def mostrar_errores(self, errores):
        primero = None
        for clave, campo in self.campos.items():
            if clave in errores:
                campo.marcar_error(errores[clave])
                primero = primero or campo
        if primero:
            primero.enfocar()

    def _centrar(self, padre):
        self.update_idletasks()
        ancho, alto = self.winfo_reqwidth(), self.winfo_reqheight()
        x = padre.winfo_rootx() + (padre.winfo_width() - ancho) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - alto) // 2
        # Que nunca quede fuera de la pantalla (ni tapada por la barra de tareas)
        x = min(max(x, 0), max(self.winfo_screenwidth() - ancho, 0))
        y = min(max(y, 0), max(self.winfo_screenheight() - alto - 70, 0))
        self.geometry(f"+{x}+{y}")

    def _hacer_modal(self):
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_set()
