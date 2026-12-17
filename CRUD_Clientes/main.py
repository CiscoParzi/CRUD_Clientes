
import tkinter as tk
from tkinter import ttk, messagebox

from database import Database


# =====================================
# CONEXION A LA BASE DE DATOS
# =====================================

db = Database()


# =====================================
# FUNCIONES DE LA INTERFAZ
# =====================================

def limpiar_campos():
    entrada_nombre.delete(0, tk.END)
    entrada_telefono.delete(0, tk.END)
    entrada_correo.delete(0, tk.END)

    tabla.selection_remove(tabla.selection())


def listar_clientes():

    for fila in tabla.get_children():
        tabla.delete(fila)

    clientes = db.listar_clientes()

    for cliente in clientes:
        tabla.insert("", tk.END, values=cliente)


# CREATE
def agregar_cliente():

    nombre = entrada_nombre.get().strip()
    telefono = entrada_telefono.get().strip()
    correo = entrada_correo.get().strip()

    if not nombre:
        messagebox.showwarning(
            "Advertencia",
            "El nombre es obligatorio."
        )
        return

    db.agregar_cliente(nombre, telefono, correo)

    listar_clientes()
    limpiar_campos()

    messagebox.showinfo(
        "Éxito",
        "Cliente agregado correctamente."
    )


# SELECCIONAR CLIENTE
def seleccionar_cliente(event):

    seleccionado = tabla.selection()

    if seleccionado:

        datos = tabla.item(
            seleccionado[0],
            "values"
        )

        limpiar_entradas()

        entrada_nombre.insert(0, datos[1])
        entrada_telefono.insert(0, datos[2])
        entrada_correo.insert(0, datos[3])


def limpiar_entradas():

    entrada_nombre.delete(0, tk.END)
    entrada_telefono.delete(0, tk.END)
    entrada_correo.delete(0, tk.END)


# UPDATE
def editar_cliente():

    seleccionado = tabla.selection()

    if not seleccionado:
        messagebox.showwarning(
            "Advertencia",
            "Selecciona un cliente."
        )
        return

    datos = tabla.item(
        seleccionado[0],
        "values"
    )

    cliente_id = datos[0]

    nombre = entrada_nombre.get().strip()
    telefono = entrada_telefono.get().strip()
    correo = entrada_correo.get().strip()

    if not nombre:
        messagebox.showwarning(
            "Advertencia",
            "El nombre es obligatorio."
        )
        return

    db.editar_cliente(
        cliente_id,
        nombre,
        telefono,
        correo
    )

    listar_clientes()
    limpiar_campos()

    messagebox.showinfo(
        "Éxito",
        "Cliente actualizado correctamente."
    )


# DELETE
def eliminar_cliente():

    seleccionado = tabla.selection()

    if not seleccionado:
        messagebox.showwarning(
            "Advertencia",
            "Selecciona un cliente."
        )
        return

    datos = tabla.item(
        seleccionado[0],
        "values"
    )

    cliente_id = datos[0]

    confirmar = messagebox.askyesno(
        "Confirmar",
        "¿Deseas eliminar este cliente?"
    )

    if confirmar:

        db.eliminar_cliente(cliente_id)

        listar_clientes()
        limpiar_campos()

        messagebox.showinfo(
            "Éxito",
            "Cliente eliminado correctamente."
        )


# =====================================
# VENTANA PRINCIPAL
# =====================================

ventana = tk.Tk()

ventana.title("Sistema de Gestión de Clientes")
ventana.geometry("850x550")
ventana.resizable(False, False)
ventana.configure(bg="#f0f2f5")


# =====================================
# TITULO
# =====================================

titulo = tk.Label(
    ventana,
    text="GESTIÓN DE CLIENTES",
    font=("Arial", 20, "bold"),
    bg="#f0f2f5",
    fg="#1f2937"
)

titulo.pack(pady=15)


# =====================================
# FORMULARIO
# =====================================

formulario = tk.LabelFrame(
    ventana,
    text="Datos del cliente",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=15
)

formulario.pack(fill="x", padx=20, pady=10)


# Nombre
tk.Label(
    formulario,
    text="Nombre:"
).grid(row=0, column=0, padx=10, pady=8)

entrada_nombre = tk.Entry(
    formulario,
    width=30
)

entrada_nombre.grid(row=0, column=1, padx=10, pady=8)


# Telefono
tk.Label(
    formulario,
    text="Teléfono:"
).grid(row=0, column=2, padx=10, pady=8)

entrada_telefono = tk.Entry(
    formulario,
    width=25
)

entrada_telefono.grid(row=0, column=3, padx=10, pady=8)


# Correo
tk.Label(
    formulario,
    text="Correo:"
).grid(row=1, column=0, padx=10, pady=8)

entrada_correo = tk.Entry(
    formulario,
    width=30
)

entrada_correo.grid(row=1, column=1, padx=10, pady=8)


# =====================================
# BOTONES
# =====================================

botones = tk.Frame(ventana)

botones.pack(pady=10)


tk.Button(
    botones,
    text="Agregar",
    width=15,
    bg="#16a34a",
    fg="white",
    command=agregar_cliente
).grid(row=0, column=0, padx=5)


tk.Button(
    botones,
    text="Editar",
    width=15,
    bg="#2563eb",
    fg="white",
    command=editar_cliente
).grid(row=0, column=1, padx=5)


tk.Button(
    botones,
    text="Eliminar",
    width=15,
    bg="#dc2626",
    fg="white",
    command=eliminar_cliente
).grid(row=0, column=2, padx=5)


tk.Button(
    botones,
    text="Limpiar",
    width=15,
    bg="#64748b",
    fg="white",
    command=limpiar_campos
).grid(row=0, column=3, padx=5)


# =====================================
# TABLA DE CLIENTES
# =====================================

marco_tabla = tk.LabelFrame(
    ventana,
    text="Listado de clientes",
    font=("Arial", 11, "bold"),
    padx=10,
    pady=10
)

marco_tabla.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)


columnas = (
    "ID",
    "Nombre",
    "Teléfono",
    "Correo"
)


tabla = ttk.Treeview(
    marco_tabla,
    columns=columnas,
    show="headings",
    height=10
)


tabla.heading("ID", text="ID")
tabla.heading("Nombre", text="Nombre")
tabla.heading("Teléfono", text="Teléfono")
tabla.heading("Correo", text="Correo electrónico")


tabla.column("ID", width=50, anchor="center")
tabla.column("Nombre", width=200)
tabla.column("Teléfono", width=150)
tabla.column("Correo", width=300)


tabla.pack(fill="both", expand=True)


# Evento para seleccionar un registro
tabla.bind(
    "<<TreeviewSelect>>",
    seleccionar_cliente
)


# =====================================
# INICIAR APLICACION
# =====================================

listar_clientes()


# Cerrar conexión al salir
def cerrar_aplicacion():

    db.cerrar_conexion()
    ventana.destroy()


ventana.protocol(
    "WM_DELETE_WINDOW",
    cerrar_aplicacion
)


ventana.mainloop()
