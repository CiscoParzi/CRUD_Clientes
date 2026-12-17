import sys
from tkinter import ttk

COLOR = {
    "tinta": "#0f172a",           # encabezado
    "lienzo": "#f1f5f9",          # fondo de la ventana
    "superficie": "#ffffff",      # tarjetas
    "superficie_alt": "#f8fafc",  # filas alternas y encabezado de tabla
    "borde": "#e2e8f0",
    "borde_fuerte": "#cbd5e1",
    "texto": "#1e293b",
    "texto_suave": "#64748b",
    "texto_tenue": "#94a3b8",
    "primario": "#2f5bea",
    "primario_hover": "#2447c4",
    "peligro": "#dc2626",
    "peligro_fondo": "#fef2f2",
    "exito": "#15803d",
    "seleccion": "#dbe5ff",
}

FUENTE = {"win32": "Segoe UI", "darwin": "Helvetica Neue"}.get(sys.platform, "DejaVu Sans")


def aplicar_tema(ventana):
    """Registra los estilos usados por la interfaz (botones, tabla, scroll)."""
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")

    def boton(nombre, fondo, hover, texto, borde, borde_hover=None):
        estilo.configure(
            nombre,
            background=fondo, foreground=texto,
            bordercolor=borde, lightcolor=fondo, darkcolor=fondo,
            focuscolor=texto, borderwidth=1,
            padding=(14, 9), font=(FUENTE, 10, "bold"),
        )
        estilo.map(
            nombre,
            background=[("disabled", COLOR["superficie_alt"]),
                        ("pressed", hover), ("active", hover)],
            foreground=[("disabled", COLOR["texto_tenue"])],
            bordercolor=[("disabled", COLOR["borde"]),
                         ("active", borde_hover or hover)],
            lightcolor=[("disabled", COLOR["superficie_alt"]), ("active", hover)],
            darkcolor=[("disabled", COLOR["superficie_alt"]), ("active", hover)],
        )

    boton("Primario.TButton",
          COLOR["primario"], COLOR["primario_hover"], "white",
          COLOR["primario"])
    boton("Secundario.TButton",
          COLOR["superficie"], COLOR["lienzo"], COLOR["texto"],
          COLOR["borde_fuerte"], COLOR["texto_tenue"])
    boton("Peligro.TButton",
          COLOR["superficie"], COLOR["peligro_fondo"], COLOR["peligro"],
          COLOR["peligro"])

    # Tabla
    estilo.configure(
        "Tabla.Treeview",
        background=COLOR["superficie"], fieldbackground=COLOR["superficie"],
        foreground=COLOR["texto"], font=(FUENTE, 10),
        rowheight=38, borderwidth=0,
    )
    estilo.layout("Tabla.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    estilo.map(
        "Tabla.Treeview",
        background=[("selected", COLOR["seleccion"])],
        foreground=[("selected", COLOR["tinta"])],
    )
    estilo.configure(
        "Tabla.Treeview.Heading",
        background=COLOR["superficie_alt"], foreground=COLOR["texto_suave"],
        font=(FUENTE, 9, "bold"), relief="flat", borderwidth=0,
        padding=(4, 10),
    )
    estilo.map("Tabla.Treeview.Heading",
               background=[("active", COLOR["borde"])])

    # Barra de desplazamiento fina, sin flechas
    estilo.layout("Fina.Vertical.TScrollbar", [
        ("Vertical.Scrollbar.trough", {
            "sticky": "ns",
            "children": [("Vertical.Scrollbar.thumb",
                          {"expand": "1", "sticky": "nswe"})],
        })
    ])
    estilo.configure(
        "Fina.Vertical.TScrollbar",
        troughcolor=COLOR["superficie_alt"], background=COLOR["borde_fuerte"],
        bordercolor=COLOR["superficie_alt"], lightcolor=COLOR["borde_fuerte"],
        darkcolor=COLOR["borde_fuerte"], arrowsize=12, gripcount=0,
    )
    estilo.map("Fina.Vertical.TScrollbar",
               background=[("active", COLOR["texto_tenue"])])

    # Listas desplegables (estado, tipo, departamento, fecha)
    for nombre, borde, borde_foco in (
        ("TCombobox", COLOR["borde_fuerte"], COLOR["primario"]),
        ("Error.TCombobox", COLOR["peligro"], COLOR["peligro"]),
    ):
        estilo.configure(
            nombre,
            fieldbackground=COLOR["superficie"], background=COLOR["superficie_alt"],
            foreground=COLOR["texto"], arrowcolor=COLOR["texto_suave"],
            bordercolor=borde, lightcolor=borde, darkcolor=borde,
            padding=(8, 7), arrowsize=16,
        )
        estilo.map(
            nombre,
            fieldbackground=[("readonly", COLOR["superficie"])],
            selectbackground=[("readonly", COLOR["superficie"])],
            selectforeground=[("readonly", COLOR["texto"])],
            bordercolor=[("focus", borde_foco)],
            lightcolor=[("focus", borde_foco)],
            darkcolor=[("focus", borde_foco)],
        )

    ventana.option_add("*TCombobox*Listbox.font", (FUENTE, 10))
    ventana.option_add("*TCombobox*Listbox.selectBackground", COLOR["seleccion"])
    ventana.option_add("*TCombobox*Listbox.selectForeground", COLOR["tinta"])
