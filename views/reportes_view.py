import customtkinter as ctk
from tkinter import filedialog, messagebox
from views.theme import Theme
from controllers.exportador_controller import exportar_auditoria_csv

class ReportesView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self._construir_ui()

    def _construir_ui(self):
        lbl_titulo = ctk.CTkLabel(self, text="Exportación de Reportes", font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN)
        lbl_titulo.pack(anchor="w", pady=(0, 15))

        card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        card.pack(fill="both", expand=True, padx=20, pady=10)

        lbl_desc = ctk.CTkLabel(
            card, 
            text="Generá un reporte completo en formato CSV con el historial inmutable de todos los movimientos.\nEste archivo utiliza codificación UTF-8 con separadores estándar para Excel y Power BI.",
            font=Theme.fuente_normal, 
            text_color=Theme.TEXT_MUTED,
            justify="left"
        )
        lbl_desc.pack(anchor="w", padx=30, pady=(30, 20))

        btn_exportar = ctk.CTkButton(
            card, 
            text="📊 Exportar Auditoría a CSV", 
            font=Theme.fuente_subtitulo, 
            fg_color=Theme.ACCENT, 
            hover_color=Theme.ACCENT_HOVER, 
            text_color="#FFFFFF", 
            height=48, 
            command=self._exportar
        )
        btn_exportar.pack(anchor="w", padx=30, pady=10)

    def _exportar(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivos CSV", "*.csv")],
            title="Guardar Reporte de Auditoría"
        )
        if not ruta:
            return

        exito, msg = exportar_auditoria_csv(ruta)
        if exito:
            messagebox.showinfo("Éxito", msg)
        else:
            messagebox.showerror("Error", msg)