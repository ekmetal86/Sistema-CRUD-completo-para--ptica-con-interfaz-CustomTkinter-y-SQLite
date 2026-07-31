import customtkinter as ctk
from tkinter import ttk
from views.theme import Theme
from controllers.auditoria_controller import obtener_historial_movimientos

class AuditoriaView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self._construir_ui()
        self.cargar_historial()

    def _construir_ui(self):
        lbl_titulo = ctk.CTkLabel(self, text="Auditoría General de Movimientos", font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN)
        lbl_titulo.pack(anchor="w", pady=(0, 15))

        style = ttk.Style()
        style.configure("Auditoria.Treeview", background=Theme.BG_CARD, foreground=Theme.TEXT_MAIN, fieldbackground=Theme.BG_CARD, rowheight=30, font=Theme.fuente_normal)
        style.configure("Auditoria.Treeview.Heading", background=Theme.BG_SIDEBAR, foreground=Theme.ACCENT, font=Theme.fuente_subtitulo)

        columnas = ("id", "fecha", "tipo", "marca", "modelo", "color", "cantidad")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", style="Auditoria.Treeview")

        headers = [("ID", 60), ("Fecha y Hora", 150), ("Tipo", 100), ("Marca", 130), ("Modelo", 150), ("Color", 110), ("Cantidad", 90)]
        for col, (texto, ancho) in zip(columnas, headers):
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=ancho, anchor="center" if col in ("id", "fecha", "tipo", "cantidad") else "w")

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Tags de resalte por tipo de operación
        self.tabla.tag_configure("INGRESO", foreground=Theme.SUCCESS)
        self.tabla.tag_configure("VENTA", foreground=Theme.TEXT_MAIN)
        self.tabla.tag_configure("BAJA", foreground=Theme.DANGER)

    def cargar_historial(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        registros = obtener_historial_movimientos()
        for r in registros:
            # r: (id_mov, fecha, tipo_movimiento, marca, modelo, color, cantidad)
            tipo = r[2]
            self.tabla.insert("", "end", values=r, tags=(tipo,))