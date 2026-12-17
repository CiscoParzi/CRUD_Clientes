import tkinter as tk
from tkinter import messagebox, ttk

from tema import COLOR, FUENTE, aplicar_tema

COLUMNAS = {
    "id": "ID",
    "nombre": "Nombre",
    "telefono": "Teléfono",
    "correo": "Correo electrónico",
}

CAMPOS = ("nombre", "telefono", "correo")

# Componente reutilizable: campo de formulario con validación visual

class Campo(tk.Frame):
    """Etiqueta, entrada de texto y mensaje de error bajo el campo."""

    def __init__(self, padre, etiqueta, al_enviar=None):
        super().__init__(padre, bg=COLOR["superficie"])

        tk.Label(
            self, text=etiqueta, anchor="w",
            font=(FUENTE, 9, "bold"),
            fg=COLOR["texto"], bg=COLOR["superficie"],
        ).pack(fill="x")

        self.var = tk.StringVar()
        self.entrada = tk.Entry(
            self, textvariable=self.var,
            font=(FUENTE, 11), relief="flat",
            bg=COLOR["superficie"], fg=COLOR["texto"],
            insertbackground=COLOR["texto"],
            highlightthickness=1,
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )
        self.entrada.pack(fill="x", pady=(4, 0), ipady=6)

        # El espacio del mensaje de error siempre está reservado
        # para que el formulario no "salte" al aparecer un error.
        self.error = tk.Label(
            self, text="", anchor="w",
            font=(FUENTE, 9),
            fg=COLOR["peligro"], bg=COLOR["superficie"],
        )
        self.error.pack(fill="x", pady=(3, 0))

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

    def marcar_error(self, mensaje):
        self.error.config(text=mensaje)
        self.entrada.config(
            highlightbackground=COLOR["peligro"],
            highlightcolor=COLOR["peligro"],
        )

    def quitar_error(self):
        self.error.config(text="")
        self.entrada.config(
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )


# Ventana principal

class Vista(tk.Tk):

    def __init__(self, controlador):
        super().__init__()

        self.c = controlador
        self._aviso_id = None

        self._configurar_ventana()
        aplicar_tema(self)
        self._construir_encabezado()
        self._construir_barra_estado()
        self._construir_cuerpo()
        self._configurar_atajos()

        self.modo_edicion(False)

   
    # Construcción
   
    def _configurar_ventana(self):
        self.title("Gestión de clientes")
        self.configure(bg=COLOR["lienzo"])
        self.minsize(940, 620)

        ancho, alto = 1060, 680
        x = (self.winfo_screenwidth() - ancho) // 2
        y = max((self.winfo_screenheight() - alto) // 2 - 30, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.protocol("WM_DELETE_WINDOW", self.c.cerrar)

    def _configurar_atajos(self):
        self.bind("<Escape>", lambda _e: self.c.limpiar_formulario())
        self.bind("<Control-f>", self._enfocar_busqueda)
        self.bind("<Control-F>", self._enfocar_busqueda)

    def _tarjeta(self, padre):
        return tk.Frame(
            padre, bg=COLOR["superficie"],
            highlightthickness=1, highlightbackground=COLOR["borde"],
            highlightcolor=COLOR["borde"],
        )

    def _construir_encabezado(self):
        encabezado = tk.Frame(self, bg=COLOR["tinta"])
        encabezado.pack(side="top", fill="x")

        texto = tk.Frame(encabezado, bg=COLOR["tinta"])
        texto.pack(side="left", padx=28, pady=16)

        tk.Label(
            texto, text="Gestión de clientes", anchor="w",
            font=(FUENTE, 17, "bold"), fg="white", bg=COLOR["tinta"],
        ).pack(fill="x")
        tk.Label(
            texto, text="Registra, busca y actualiza los datos de contacto.",
            anchor="w", font=(FUENTE, 10),
            fg=COLOR["texto_tenue"], bg=COLOR["tinta"],
        ).pack(fill="x", pady=(2, 0))

    def _construir_barra_estado(self):
        barra = tk.Frame(self, bg=COLOR["superficie"])
        barra.pack(side="bottom", fill="x")

        tk.Frame(barra, height=1, bg=COLOR["borde"]).pack(fill="x")

        self.lbl_estado = tk.Label(
            barra, text="Listo", anchor="w",
            font=(FUENTE, 9), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        )
        self.lbl_estado.pack(side="left", padx=24, pady=8)

        self.lbl_contador = tk.Label(
            barra, text="", anchor="e",
            font=(FUENTE, 9), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        )
        self.lbl_contador.pack(side="right", padx=24)

    def _construir_cuerpo(self):
        cuerpo = tk.Frame(self, bg=COLOR["lienzo"])
        cuerpo.pack(side="top", fill="both", expand=True, padx=24, pady=20)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        self._construir_formulario(cuerpo)
        self._construir_listado(cuerpo)

    def _construir_formulario(self, padre):
        tarjeta = self._tarjeta(padre)
        tarjeta.grid(row=0, column=0, sticky="ns", padx=(0, 20))
        tarjeta.configure(width=340)
        tarjeta.pack_propagate(False)

        interior = tk.Frame(tarjeta, bg=COLOR["superficie"])
        interior.pack(fill="both", expand=True, padx=24, pady=22)

        self.lbl_titulo_form = tk.Label(
            interior, anchor="w", font=(FUENTE, 14, "bold"),
            fg=COLOR["tinta"], bg=COLOR["superficie"],
        )
        self.lbl_titulo_form.pack(fill="x")

        self.lbl_ayuda = tk.Label(
            interior, anchor="w", justify="left", wraplength=280,
            font=(FUENTE, 9), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        )
        self.lbl_ayuda.pack(fill="x", pady=(4, 18))

        self.campos = {
            "nombre": Campo(interior, "Nombre", self.c.guardar),
            "telefono": Campo(interior, "Teléfono (opcional)", self.c.guardar),
            "correo": Campo(interior, "Correo electrónico (opcional)", self.c.guardar),
        }
        for clave in CAMPOS:
            self.campos[clave].pack(fill="x", pady=(0, 6))

        self.btn_guardar = ttk.Button(
            interior, style="Primario.TButton", cursor="hand2",
            command=self.c.guardar,
        )
        self.btn_guardar.pack(fill="x", pady=(10, 8))

        self.btn_limpiar = ttk.Button(
            interior, style="Secundario.TButton", cursor="hand2",
            command=self.c.limpiar_formulario,
        )
        self.btn_limpiar.pack(fill="x")

    def _construir_listado(self, padre):
        tarjeta = self._tarjeta(padre)
        tarjeta.grid(row=0, column=1, sticky="nsew")

        # --- Barra superior: búsqueda y eliminar ---
        barra = tk.Frame(tarjeta, bg=COLOR["superficie"])
        barra.pack(fill="x", padx=20, pady=16)

        self.busqueda = tk.StringVar()
        self.entrada_busqueda = tk.Entry(
            barra, textvariable=self.busqueda, width=36,
            font=(FUENTE, 10), relief="flat",
            bg=COLOR["superficie"], fg=COLOR["texto"],
            insertbackground=COLOR["texto"],
            highlightthickness=1,
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )
        self.entrada_busqueda.pack(side="left", ipady=6)

        self.lbl_placeholder = tk.Label(
            self.entrada_busqueda, text="Buscar por nombre, teléfono o correo",
            font=(FUENTE, 10), fg=COLOR["texto_tenue"], bg=COLOR["superficie"],
            cursor="xterm",
        )
        self.lbl_placeholder.place(x=8, rely=0.5, anchor="w")
        self.lbl_placeholder.bind("<Button-1>", lambda _e: self.entrada_busqueda.focus_set())

        self.entrada_busqueda.bind("<Escape>", self._borrar_busqueda)
        self.busqueda.trace_add("write", lambda *_: self._al_buscar())

        self.btn_eliminar = ttk.Button(
            barra, text="Eliminar", style="Peligro.TButton", cursor="hand2",
            command=self.c.eliminar_cliente,
        )
        self.btn_eliminar.pack(side="right")
        self.habilitar_eliminar(False)

        tk.Frame(tarjeta, height=1, bg=COLOR["borde"]).pack(fill="x")

        # --- Tabla ---
        contenedor = tk.Frame(tarjeta, bg=COLOR["superficie"])
        contenedor.pack(fill="both", expand=True)

        self.tabla = ttk.Treeview(
            contenedor, style="Tabla.Treeview",
            columns=list(COLUMNAS), show="headings", selectmode="browse",
        )
        self.scroll = ttk.Scrollbar(
            contenedor, orient="vertical", style="Fina.Vertical.TScrollbar",
            command=self.tabla.yview,
        )
        self.tabla.configure(yscrollcommand=self._ajustar_scroll)

        anchos = {"id": 50, "nombre": 170, "telefono": 120, "correo": 220}
        for col, titulo in COLUMNAS.items():
            self.tabla.heading(col, text=titulo, anchor="w",
                               command=lambda c=col: self.c.ordenar_por(c))
            self.tabla.column(col, width=anchos[col], anchor="w",
                              stretch=(col != "id"), minwidth=anchos[col] // 2)

        self.tabla.tag_configure("par", background=COLOR["superficie"])
        self.tabla.tag_configure("impar", background=COLOR["superficie_alt"])
        self.tabla.pack(side="left", fill="both", expand=True)

        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.tabla.bind("<Button-1>", self._al_clic_tabla, add="+")
        self.tabla.bind("<Delete>", lambda _e: self.c.eliminar_cliente())

        # Mensaje cuando no hay filas que mostrar (se coloca sobre la tabla)
        self.lbl_vacio = tk.Label(
            contenedor, justify="center",
            font=(FUENTE, 10), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        )

    # Eventos internos (se traducen a llamadas al controlador)
    
    def _al_seleccionar(self, _evento=None):
        seleccion = self.seleccion()
        self.habilitar_eliminar(seleccion is not None)
        self.c.al_seleccionar(seleccion)

    def _al_clic_tabla(self, evento):
        # Clic en una zona vacía de la tabla: salir del modo edición
        if self.tabla.identify_region(evento.x, evento.y) == "nothing":
            self.c.limpiar_formulario()

    def _al_buscar(self):
        if self.busqueda.get():
            self.lbl_placeholder.place_forget()
        else:
            self.lbl_placeholder.place(x=8, rely=0.5, anchor="w")
        self.c.al_buscar()

    def _borrar_busqueda(self, _evento=None):
        self.busqueda.set("")
        return "break"  # evita que Escape también cancele la edición

    def _enfocar_busqueda(self, _evento=None):
        self.entrada_busqueda.focus_set()
        self.entrada_busqueda.select_range(0, "end")
        return "break"

    def _ajustar_scroll(self, primero, ultimo):
        """Muestra la barra de desplazamiento solo si la lista no cabe."""
        self.scroll.set(primero, ultimo)
        if float(primero) <= 0 and float(ultimo) >= 1:
            self.scroll.pack_forget()
        elif not self.scroll.winfo_ismapped():
            self.scroll.pack(side="right", fill="y", before=self.tabla)


    # API pública: lo que el controlador usa para actualizar la pantalla
   
    # Formulario
    def datos_formulario(self):
        return tuple(self.campos[clave].obtener() for clave in CAMPOS)

    def cargar_formulario(self, nombre, telefono, correo):
        self.campos["nombre"].establecer(nombre)
        self.campos["telefono"].establecer(telefono)
        self.campos["correo"].establecer(correo)

    def vaciar_formulario(self):
        for campo in self.campos.values():
            campo.limpiar()

    def mostrar_errores(self, errores):
        """errores: dict {"nombre": "mensaje", ...}"""
        primero = None
        for clave in CAMPOS:
            if clave in errores:
                self.campos[clave].marcar_error(errores[clave])
                primero = primero or clave
        if primero:
            self.campos[primero].enfocar()

    def enfocar_nombre(self):
        self.campos["nombre"].enfocar()

    def modo_edicion(self, editando):
        self.lbl_titulo_form.config(
            text="Editar cliente" if editando else "Nuevo cliente")
        self.lbl_ayuda.config(
            text=("Modifica los datos y guarda los cambios." if editando
                  else "Solo el nombre es obligatorio."))
        self.btn_guardar.config(
            text="Guardar cambios" if editando else "Agregar cliente")
        self.btn_limpiar.config(
            text="Cancelar edición" if editando else "Limpiar formulario")

    # Tabla
    def mostrar_clientes(self, filas, total, consulta, seleccionado=None):
        """Dibuja las filas; `total` es el número de clientes sin filtrar."""
        self.tabla.delete(*self.tabla.get_children())
        for i, cliente in enumerate(filas):
            self.tabla.insert(
                "", "end", iid=str(cliente[0]), values=cliente,
                tags=("impar" if i % 2 else "par",),
            )

        if seleccionado and self.tabla.exists(seleccionado):
            self.tabla.selection_set(seleccionado)
            self.tabla.see(seleccionado)

        self._actualizar_vacio(len(filas), consulta)
        self._actualizar_contador(len(filas), total)

    def mostrar_orden(self, columna, descendente):
        for col, titulo in COLUMNAS.items():
            flecha = ""
            if col == columna:
                flecha = "  ▼" if descendente else "  ▲"
            self.tabla.heading(col, text=titulo + flecha)

    def seleccion(self):
        seleccion = self.tabla.selection()
        return seleccion[0] if seleccion else None

    def deseleccionar(self):
        seleccion = self.tabla.selection()
        if seleccion:
            self.tabla.selection_remove(*seleccion)

    def habilitar_eliminar(self, habilitado):
        self.btn_eliminar.state(["!disabled"] if habilitado else ["disabled"])

    def _actualizar_vacio(self, mostradas, consulta):
        if mostradas:
            self.lbl_vacio.place_forget()
            return

        if consulta:
            texto = f"Ningún cliente coincide con «{consulta}»."
        else:
            texto = ("Aún no hay clientes.\n"
                     "Completa el formulario para agregar el primero.")

        self.lbl_vacio.config(text=texto)
        self.lbl_vacio.place(relx=0.5, rely=0.5, anchor="center")

    def _actualizar_contador(self, mostradas, total):
        palabra = "cliente" if total == 1 else "clientes"
        if mostradas == total:
            texto = f"{total} {palabra}"
        else:
            texto = f"{mostradas} de {total} {palabra}"
        self.lbl_contador.config(text=texto)

    # Búsqueda
    def texto_busqueda(self):
        return self.busqueda.get().strip()

    def limpiar_busqueda(self):
        self.busqueda.set("")

    # Mensajes
    def avisar(self, texto, error=False):
        """Muestra un mensaje temporal en la barra de estado."""
        if self._aviso_id:
            self.after_cancel(self._aviso_id)

        self.lbl_estado.config(
            text=texto,
            fg=COLOR["peligro"] if error else COLOR["exito"],
        )
        self._aviso_id = self.after(4500, self._restablecer_aviso)

    def _restablecer_aviso(self):
        self._aviso_id = None
        self.lbl_estado.config(text="Listo", fg=COLOR["texto_suave"])

    def mostrar_error(self, titulo, mensaje):
        messagebox.showerror(titulo, mensaje)

    def confirmar_eliminar(self, nombre):
        return messagebox.askyesno(
            "Eliminar cliente",
            f"¿Eliminar a {nombre}?\nEsta acción no se puede deshacer.",
            icon="warning",
        )
