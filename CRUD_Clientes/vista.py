import tkinter as tk
from tkinter import messagebox, ttk

from formulario import FormularioCliente, formatear_fecha
from tema import COLOR, FUENTE, aplicar_tema

# Las claves coinciden con los nombres de los datos del cliente.
COLUMNAS = {
    "id": "ID",
    "nombre": "Nombre",
    "telefono": "Teléfono",
    "correo": "Correo electrónico",
    "empresa": "Empresa",
    "tipo": "Tipo",
    "estado": "Estado",
    "fecha_registro": "Registro",
}

ANCHOS = {
    "id": 50, "nombre": 190, "telefono": 120, "correo": 230,
    "empresa": 150, "tipo": 90, "estado": 90, "fecha_registro": 100,
}


class Vista(tk.Tk):

    def __init__(self, controlador):
        super().__init__()

        self.c = controlador
        self._aviso_id = None
        self.formulario = None

        self._configurar_ventana()
        aplicar_tema(self)
        self._construir_encabezado()
        self._construir_barra_estado()
        self._construir_listado()
        self._configurar_atajos()

        self.habilitar_acciones(False)

    
    # Construcción
    
    def _configurar_ventana(self):
        self.title("Gestión de clientes")
        self.configure(bg=COLOR["lienzo"])
        self.minsize(1000, 560)

        # Nunca más grande que la pantalla disponible
        ancho = min(1120, self.winfo_screenwidth() - 60)
        alto = min(640, self.winfo_screenheight() - 100)
        x = (self.winfo_screenwidth() - ancho) // 2
        y = max((self.winfo_screenheight() - alto) // 2 - 30, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self.protocol("WM_DELETE_WINDOW", self.c.cerrar)

    def _configurar_atajos(self):
        self.bind("<Control-f>", self._enfocar_busqueda)
        self.bind("<Control-F>", self._enfocar_busqueda)
        self.bind("<Control-n>", lambda _e: self.c.nuevo_cliente())
        self.bind("<Control-N>", lambda _e: self.c.nuevo_cliente())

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
            texto, text="Registra, busca y actualiza los datos de tus clientes.",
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

    def _construir_listado(self):
        cuerpo = tk.Frame(self, bg=COLOR["lienzo"])
        cuerpo.pack(side="top", fill="both", expand=True, padx=24, pady=20)

        tarjeta = tk.Frame(
            cuerpo, bg=COLOR["superficie"],
            highlightthickness=1, highlightbackground=COLOR["borde"],
            highlightcolor=COLOR["borde"],
        )
        tarjeta.pack(fill="both", expand=True)

        # --- Barra superior: búsqueda y acciones ---
        barra = tk.Frame(tarjeta, bg=COLOR["superficie"])
        barra.pack(fill="x", padx=20, pady=16)

        self.busqueda = tk.StringVar()
        self.entrada_busqueda = tk.Entry(
            barra, textvariable=self.busqueda, width=40,
            font=(FUENTE, 10), relief="flat",
            bg=COLOR["superficie"], fg=COLOR["texto"],
            insertbackground=COLOR["texto"],
            highlightthickness=1,
            highlightbackground=COLOR["borde_fuerte"],
            highlightcolor=COLOR["primario"],
        )
        self.entrada_busqueda.pack(side="left", ipady=6)

        self.lbl_placeholder = tk.Label(
            self.entrada_busqueda, text="Buscar por nombre, teléfono, correo o empresa",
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

        self.btn_editar = ttk.Button(
            barra, text="Editar", style="Secundario.TButton", cursor="hand2",
            command=self.c.editar_cliente,
        )
        self.btn_editar.pack(side="right", padx=(0, 8))

        ttk.Button(
            barra, text="Nuevo cliente", style="Primario.TButton", cursor="hand2",
            command=self.c.nuevo_cliente,
        ).pack(side="right", padx=(0, 8))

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

        for col, titulo in COLUMNAS.items():
            self.tabla.heading(col, text=titulo, anchor="w",
                               command=lambda c=col: self.c.ordenar_por(c))
            self.tabla.column(col, width=ANCHOS[col], anchor="w",
                              stretch=(col != "id"), minwidth=ANCHOS[col] // 2)

        self.tabla.tag_configure("par", background=COLOR["superficie"])
        self.tabla.tag_configure("impar", background=COLOR["superficie_alt"])
        self.tabla.tag_configure("inactivo", foreground=COLOR["texto_tenue"])
        self.tabla.pack(side="left", fill="both", expand=True)

        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.tabla.bind("<Button-1>", self._al_clic_tabla, add="+")
        self.tabla.bind("<Double-1>", self._al_doble_clic)
        self.tabla.bind("<Return>", lambda _e: self.c.editar_cliente())
        self.tabla.bind("<Delete>", lambda _e: self.c.eliminar_cliente())

        # Mensaje cuando no hay filas que mostrar (se coloca sobre la tabla)
        self.lbl_vacio = tk.Label(
            contenedor, justify="center",
            font=(FUENTE, 10), fg=COLOR["texto_suave"], bg=COLOR["superficie"],
        )

    # Eventos internos (se traducen a llamadas al controlador)
   
    def _al_seleccionar(self, _evento=None):
        self.habilitar_acciones(self.seleccion() is not None)

    def _al_clic_tabla(self, evento):
        # Clic en una zona vacía de la tabla: quitar la selección
        if self.tabla.identify_region(evento.x, evento.y) == "nothing":
            self.deseleccionar()

    def _al_doble_clic(self, evento):
        if self.tabla.identify_region(evento.x, evento.y) == "cell":
            self.c.editar_cliente()

    def _al_buscar(self):
        if self.busqueda.get():
            self.lbl_placeholder.place_forget()
        else:
            self.lbl_placeholder.place(x=8, rely=0.5, anchor="w")
        self.c.al_buscar()

    def _borrar_busqueda(self, _evento=None):
        self.busqueda.set("")
        return "break"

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
    
    def abrir_formulario(self, cliente, al_guardar):
        """Abre la ventana de edición. cliente=None para uno nuevo."""
        self.formulario = FormularioCliente(self, cliente, al_guardar)
        return self.formulario

    # Tabla
    def mostrar_clientes(self, filas, total, consulta, seleccionado=None):
        """Dibuja las filas; `total` es el número de clientes sin filtrar."""
        self.tabla.delete(*self.tabla.get_children())

        for i, cliente in enumerate(filas):
            valores = []
            for col in COLUMNAS:
                valor = cliente[col]
                if col == "fecha_registro":
                    valor = formatear_fecha(valor)
                valores.append(valor if valor != "" else "—")

            etiquetas = ["impar" if i % 2 else "par"]
            if cliente["estado"] == "Inactivo":
                etiquetas.append("inactivo")

            self.tabla.insert(
                "", "end", iid=str(cliente["id"]),
                values=valores, tags=tuple(etiquetas),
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

    def habilitar_acciones(self, habilitado):
        estado = ["!disabled"] if habilitado else ["disabled"]
        self.btn_editar.state(estado)
        self.btn_eliminar.state(estado)

    def _actualizar_vacio(self, mostradas, consulta):
        if mostradas:
            self.lbl_vacio.place_forget()
            return

        if consulta:
            texto = f"Ningún cliente coincide con «{consulta}»."
        else:
            texto = ("Aún no hay clientes.\n"
                     "Usa «Nuevo cliente» para agregar el primero.")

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
        messagebox.showerror(titulo, mensaje, parent=self.grab_current() or self)

    def confirmar_eliminar(self, nombre):
        return messagebox.askyesno(
            "Eliminar cliente",
            f"¿Eliminar a {nombre}?\nEsta acción no se puede deshacer.",
            icon="warning", parent=self,
        )

        
