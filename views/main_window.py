import sys
import os
import customtkinter as ctk

# Truco para que Python sepa navegar hacia la raíz y encuentre 'views' o 'controllers'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from views.carga_view import CargaView
from views.dashboard_view import DashboardView
from views.inventario_view import InventarioView  # <-- NUEVO IMPORT
from views.theme import Theme

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración básica de la ventana de la óptica
        self.title("Óptica Knudsen - Gestión de Inventario")
        self.geometry("1100x650")
        self.minsize(900, 550)
        
        # Forzamos el color de fondo de la ventana principal usando nuestro Theme
        self.configure(fg_color=Theme.BG_MAIN)
        
        # CONFIGURACIÓN DEL GRID RESPONSIVO
        # Columna 0 (Sidebar) - Columna 1 (Contenido central)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=5)
        self.grid_rowconfigure(0, weight=1) # Fila única que ocupa todo el alto
        
        # Renderizar componentes base
        self._construir_sidebar()
        self._construir_contenedor_principal()
        
    def _construir_sidebar(self):
        """Crea el menú lateral de navegación."""
        # El sticky="nsew" obliga al frame a estirarse en todas las direcciones (North, South, East, West)
        self.sidebar = ctk.CTkFrame(self, fg_color=Theme.BG_SIDEBAR, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Logotipo / Nombre de la banda/óptica
        lbl_logo = ctk.CTkLabel(
            self.sidebar, 
            text="EK", 
            font=Theme.fuente_titulo(), 
            text_color=Theme.ACCENT
        )
        lbl_logo.pack(pady=35, padx=20)
        
        # Botones de navegación (Estilizados sin colores fijos)
        self.btn_dashboard = ctk.CTkButton(
            self.sidebar, 
            text=" Dashboard", 
            font=Theme.fuente_normal(),
            fg_color="transparent", 
            text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN,
            anchor="w",
            command=lambda: self._cambiar_vista(DashboardView) # <-- AGREGAR ESTO
        )
        self.btn_dashboard.pack(pady=8, padx=15, fill="x")
        
        self.btn_inventario = ctk.CTkButton(
            self.sidebar, 
            text=" Inventario", 
            font=Theme.fuente_normal(),
            fg_color="transparent", 
            text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN,
            anchor="w",
            command=lambda: self._cambiar_vista(InventarioView) # <-- AGREGAR ESTO
        )
        self.btn_inventario.pack(pady=8, padx=15, fill="x")

        self.btn_carga = ctk.CTkButton(
            self.sidebar, 
            text=" Cargar Lote", 
            font=Theme.fuente_normal(),
            fg_color="transparent", 
            text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN,
            anchor="w",
            command=lambda: self._cambiar_vista(CargaView)
        )
        self.btn_carga.pack(pady=8, padx=15, fill="x")
        
        # Separador inferior decorativo / Switch de modo de luz abajo de todo
        self.switch_modo = ctk.CTkSwitch(
            self.sidebar, 
            text="Modo Oscuro", 
            font=Theme.fuente_normal(),
            text_color=Theme.TEXT_MUTED,
            command=self._alternar_modo_color
        )
        self.switch_modo.select() # Por defecto arranca activo
        self.switch_modo.pack(side="bottom", pady=25)

    def _construir_contenedor_principal(self):
        """Crea el panel dinámico e inyecta la vista del Dashboard."""
        self.area_trabajo = ctk.CTkFrame(self, fg_color="transparent")
        self.area_trabajo.grid(row=0, column=1, sticky="nsew", padx=40, pady=40)
        
        # En lugar de labels fijos, instanciamos nuestro componente Dashboard
        # y lo empaquetamos para que cubra todo el espacio disponible
        self.vista_actual = DashboardView(self.area_trabajo)
        self.vista_actual.pack(fill="both", expand=True)

    def _alternar_modo_color(self):
        if self.switch_modo.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def _cambiar_vista(self, clase_vista):
        """Destruye la pantalla actual y monta la nueva de forma limpia."""
        if hasattr(self, "vista_actual") and self.vista_actual:
            self.vista_actual.destroy() # Borramos el frame anterior de la memoria
            
        # Instanciamos la nueva vista pasándole el contenedor como padre
        self.vista_actual = clase_vista(self.area_trabajo)
        self.vista_actual.pack(fill="both", expand=True)

if __name__ == "__main__":
    # Inicializamos el modo por defecto antes de abrir la app
    ctk.set_appearance_mode("Dark")
    
    app = MainWindow()
    app.mainloop()