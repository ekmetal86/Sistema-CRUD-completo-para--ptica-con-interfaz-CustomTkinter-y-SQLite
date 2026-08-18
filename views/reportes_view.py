import os
import subprocess
import customtkinter as ctk
from tkinter import messagebox
from views.theme import Theme
from controllers.reportes_controller import generar_reporte_csv, generar_reporte_ventas_csv


class ReportesView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app

        self._construir_ui()

    def _construir_ui(self):
        # Título principal
        lbl_titulo = ctk.CTkLabel(
            self, text="Reportes y Accesos al Sistema", 
            font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN
        )
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        # Contenedor principal (Card)
        card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        card.pack(fill="both", expand=True, padx=10, pady=10)

        # --- SECCIÓN 1: EXPORTACIÓN DE REPORTES ---
        lbl_sec_reportes = ctk.CTkLabel(
            card, text="📊 Exportación de Datos (CSV)", 
            font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED
        )
        lbl_sec_reportes.pack(anchor="w", padx=20, pady=(20, 10))

        lbl_desc = ctk.CTkLabel(
            card, 
            text="Generá reportes en formato CSV de inventario actual y ventas históricas para abrir en Excel.",
            font=Theme.fuente_normal, text_color=Theme.TEXT_MUTED, justify="left"
        )
        lbl_desc.pack(anchor="w", padx=20, pady=(0, 15))

        # Botón 1: Reporte de Inventario / Stock Actual
        btn_generar_csv = ctk.CTkButton(
            card, text="📦 Generar Reporte de Stock Actual (CSV)", 
            font=Theme.fuente_subtitulo, fg_color=Theme.ACCENT, 
            hover_color=Theme.ACCENT_HOVER, text_color="#FFFFFF", height=40,
            command=self._exportar_csv
        )
        btn_generar_csv.pack(fill="x", padx=20, pady=(0, 10))

        # Botón 2: Reporte Histórico de Ventas
        btn_generar_ventas_csv = ctk.CTkButton(
            card, text="📈 Generar Reporte Histórico de Ventas (CSV)", 
            font=Theme.fuente_subtitulo, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.ACCENT_HOVER, text_color=Theme.TEXT_MAIN, 
            border_width=1, border_color=Theme.ACCENT, height=40,
            command=self._exportar_ventas_csv
        )
        btn_generar_ventas_csv.pack(fill="x", padx=20, pady=(0, 25))

        # Separador visual
        separador = ctk.CTkFrame(card, height=2, fg_color=Theme.BG_SIDEBAR)
        separador.pack(fill="x", padx=20, pady=10)

        # --- SECCIÓN 2: ACCESOS DIRECTOS A CARPETAS ---
        lbl_sec_carpetas = ctk.CTkLabel(
            card, text="📁 Explorador de Archivos y Carpetas del Sistema", 
            font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED
        )
        lbl_sec_carpetas.pack(anchor="w", padx=20, pady=(15, 10))

        frame_botones_carpetas = ctk.CTkFrame(card, fg_color="transparent")
        frame_botones_carpetas.pack(fill="x", padx=20, pady=(0, 20))
        frame_botones_carpetas.grid_columnconfigure((0, 1), weight=1)

        # Botón Carpeta Reportes
        btn_abrir_reportes = ctk.CTkButton(
            frame_botones_carpetas, text="📊 Abrir Carpeta de Reportes", 
            font=Theme.fuente_normal, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.BG_INPUT, text_color=Theme.TEXT_MAIN, height=38,
            command=lambda: self._abrir_carpeta("reportes")
        )
        btn_abrir_reportes.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        # Botón Carpeta Imágenes
        btn_abrir_imagenes = ctk.CTkButton(
            frame_botones_carpetas, text="🖼️ Abrir Carpeta de Imágenes", 
            font=Theme.fuente_normal, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.BG_INPUT, text_color=Theme.TEXT_MAIN, height=38,
            command=lambda: self._abrir_carpeta("imagenes_productos")
        )
        btn_abrir_imagenes.grid(row=0, column=1, padx=(10, 0), sticky="ew")

    def _exportar_csv(self):
        """Ejecuta la exportación del reporte de inventario mediante el controlador."""
        try:
            exito, msg = generar_reporte_csv()
            if exito:
                messagebox.showinfo("Éxito", msg)
            else:
                messagebox.showerror("Error", msg)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte de stock: {e}")

    def _exportar_ventas_csv(self):
        """Ejecuta la exportación del reporte histórico de ventas mediante el controlador."""
        try:
            exito, msg = generar_reporte_ventas_csv()
            if exito:
                messagebox.showinfo("Éxito", msg)
            else:
                messagebox.showerror("Error", msg)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte de ventas: {e}")

    def _abrir_carpeta(self, nombre_carpeta):
        """Abre la carpeta seleccionada en Windows Explorer nativo."""
        ruta_absoluta = os.path.abspath(os.path.join(os.getcwd(), nombre_carpeta))

        if not os.path.exists(ruta_absoluta):
            os.makedirs(ruta_absoluta)

        try:
            subprocess.Popen(f'explorer "{ruta_absoluta}"')
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la carpeta: {e}")