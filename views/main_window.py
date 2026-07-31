import os
import customtkinter as ctk
from PIL import Image
from views.theme import Theme

# Importación de vistas
from views.dashboard_view import DashboardView
from views.ingreso_view import IngresoView
from views.inventario_view import InventarioView
from views.ventas_view import VentasView
from views.auditoria_view import AuditoriaView
from views.reportes_view import ReportesView


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración básica de la ventana principal
        self.title("EK ÓPTICA - Sistema de Control de Stock")
        self.geometry("1100x680")
        self.minsize(950, 600)
        
        # Aplicar el tema global
        ctk.set_appearance_mode("Dark")
        self.configure(fg_color=Theme.BG_MAIN)

        self.vista_actual = None
        self.botones_nav = {}

        self._construir_layout_principal()
        
        # Cargar la vista por defecto al iniciar
        self.mostrar_vista(DashboardView)

    def _construir_layout_principal(self):
        """Crea la estructura del sidebar navegable y el contenedor central."""
        self.grid_columnconfigure(0, weight=0)  # Sidebar de ancho fijo
        self.grid_columnconfigure(1, weight=1)  # Área principal expandible
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR (Menú Lateral) ---
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0, fg_color=Theme.BG_SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)

        # --- HEADER / LOGO PNG ---
        # Busca el logo en la raíz o en assets/
        ruta_logo = "logo.png"
        if not os.path.exists(ruta_logo):
            ruta_logo = os.path.join("assets", "logo.png")

        if os.path.exists(ruta_logo):
            try:
                img_logo_pil = Image.open(ruta_logo)
                # Ajustamos el tamaño proporcional para el sidebar (ancho, alto)
                img_logo_ctk = ctk.CTkImage(
                    light_image=img_logo_pil, 
                    dark_image=img_logo_pil, 
                    size=(100, 100)
                )
                lbl_brand = ctk.CTkLabel(self.sidebar, image=img_logo_ctk, text="")
            except Exception:
                lbl_brand = ctk.CTkLabel(
                    self.sidebar, text=">|E", font=("Consolas", 32, "bold"), text_color=Theme.ACCENT
                )
        else:
            # Texto fallback si no encuentra el archivo .png
            lbl_brand = ctk.CTkLabel(
                self.sidebar, text=">|E", font=("Consolas", 32, "bold"), text_color=Theme.ACCENT
            )

        lbl_brand.grid(row=0, column=0, padx=50, pady=(20, 25), sticky="w")

        # --- BOTONES DE NAVEGACIÓN (Espaciado Uniforme) ---
        opciones_menu = [
            ("📊 Dashboard", DashboardView),
            ("📥 Ingreso Stock", IngresoView),
            ("📦 Inventario", InventarioView),
            ("🏷️ Registrar Venta", VentasView),
            ("📋 Auditoría", AuditoriaView),
            ("📈 Reportes CSV", ReportesView)
        ]

        for i, (texto, vista_class) in enumerate(opciones_menu, start=1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=texto,
                font=Theme.fuente_subtitulo,
                fg_color="transparent",
                text_color=Theme.TEXT_MAIN,
                hover_color=Theme.BG_INPUT,
                anchor="w",
                height=40,
                command=lambda v=vista_class: self.mostrar_vista(v)
            )
            btn.grid(row=i, column=0, padx=12, pady=4, sticky="ew")
            self.botones_nav[vista_class] = btn

        # --- CONTENEDOR PRINCIPAL ---
        self.contenedor_principal = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        self.contenedor_principal.grid(row=0, column=1, sticky="nsew", padx=25, pady=25)

    def mostrar_vista(self, vista_class):
        """Destruye la vista activa y renderiza la seleccionada en memoria de forma segura."""
        if self.vista_actual is not None:
            self.vista_actual.destroy()

        for cls, btn in self.botones_nav.items():
            if cls == vista_class:
                btn.configure(fg_color=Theme.ACCENT, text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color=Theme.TEXT_MAIN)

        self.vista_actual = vista_class(self.contenedor_principal, self)
        self.vista_actual.pack(fill="both", expand=True)

        if hasattr(self.vista_actual, "recargar_productos"):
            self.vista_actual.recargar_productos()