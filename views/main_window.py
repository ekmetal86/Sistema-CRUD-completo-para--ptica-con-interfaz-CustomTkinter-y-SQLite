import sys
import os
import customtkinter as ctk
from PIL import Image  # 🔥 REQUISITO: Para procesar los archivos de imagen nativos

# Ruta técnica para resolver módulos en la estructura del proyecto
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from views.carga_view import CargaView
from views.dashboard_view import DashboardView
from views.inventario_view import InventarioView  
from views.theme import Theme

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración general de la ventana principal
        self.title("Óptica Knudsen - Gestión de Inventario")
        self.geometry("1100x650")
        self.minsize(900, 550)
        self.configure(fg_color=Theme.BG_MAIN)
        
        # Configuración del Grid Responsivo (Sidebar fija, Contenido expandible)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=5)
        self.grid_rowconfigure(0, weight=1) 
        
        # Inicialización de componentes base
        self._construir_sidebar()
        self._construir_contenedor_principal()
        
    def _construir_sidebar(self):
        """Crea el menú lateral de navegación y sus controles."""
        self.sidebar = ctk.CTkFrame(self, fg_color=Theme.BG_SIDEBAR, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # 🎨 LOGOTIPO DINÁMICO CON PROGRAMACIÓN DEFENSIVA
        # Resolvemos la ruta de la carpeta assets parada desde la raíz del proyecto
        ruta_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        ruta_light = os.path.join(ruta_raiz, "assets", "logo_light.png")
        ruta_dark = os.path.join(ruta_raiz, "assets", "logo_dark.png")
        
        # Verificamos que ambos archivos existan antes de intentar montarlos en memoria
        if os.path.exists(ruta_light) and os.path.exists(ruta_dark):
            logo_imagen = ctk.CTkImage(
                light_image=Image.open(ruta_light),
                dark_image=Image.open(ruta_dark),
                size=(60, 60)  # Ajustá el tamaño (Ancho, Alto) según tu diseño final
            )
            self.lbl_logo = ctk.CTkLabel(self.sidebar, image=logo_imagen, text="")
        else:
            # Fallback de seguridad: Si no están las imágenes, la app inicia igual con texto elegante
            print("[SISTEMA - WARN] Archivos de logo no encontrados en /assets. Activando fallback de texto.")
            self.lbl_logo = ctk.CTkLabel(
                self.sidebar, text="KNUDSEN", 
                font=Theme.fuente_titulo(), text_color=Theme.ACCENT
            )
            
        self.lbl_logo.pack(pady=35, padx=20)
        
        # Botones de navegación
        self.btn_dashboard = ctk.CTkButton(
            self.sidebar, text=" Dashboard", font=Theme.fuente_normal(),
            fg_color="transparent", text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN, anchor="w",
            command=lambda: self._cambiar_vista(DashboardView, self.btn_dashboard)
        )
        self.btn_dashboard.pack(pady=8, padx=15, fill="x")
        
        self.btn_inventario = ctk.CTkButton(
            self.sidebar, text=" Inventario", font=Theme.fuente_normal(),
            fg_color="transparent", text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN, anchor="w",
            command=lambda: self._cambiar_vista(InventarioView, self.btn_inventario)
        )
        self.btn_inventario.pack(pady=8, padx=15, fill="x")

        self.btn_carga = ctk.CTkButton(
            self.sidebar, text=" Cargar Lote", font=Theme.fuente_normal(),
            fg_color="transparent", text_color=Theme.TEXT_MAIN,
            hover_color=Theme.BG_MAIN, anchor="w",
            command=lambda: self._cambiar_vista(CargaView, self.btn_carga)
        )
        self.btn_carga.pack(pady=8, padx=15, fill="x")
        
        # Lista de control interna para gestionar los estados de iluminación del menú
        self._botones_menu = [self.btn_dashboard, self.btn_inventario, self.btn_carga]
        
        # Selector de modo de color
        self.switch_modo = ctk.CTkSwitch(
            self.sidebar, text="Modo Oscuro", font=Theme.fuente_normal(),
            text_color=Theme.TEXT_MUTED, command=self._alternar_modo_color
        )
        self.switch_modo.select() 
        self.switch_modo.pack(side="bottom", pady=25)

    def _construir_contenedor_principal(self):
        """Configura el área de trabajo dinámica y monta la vista inicial."""
        self.area_trabajo = ctk.CTkFrame(self, fg_color="transparent")
        self.area_trabajo.grid(row=0, column=1, sticky="nsew", padx=40, pady=40)
        
        # Montamos la vista inicial asignándole el botón activo por defecto
        self.vista_actual = DashboardView(self.area_trabajo)
        self.vista_actual.pack(fill="both", expand=True)
        self.btn_dashboard.configure(fg_color=Theme.BG_MAIN) # Iluminamos el inicio

    def _alternar_modo_color(self):
        """Cambia dinámicamente la paleta de la interfaz entre Claro y Oscuro."""
        if self.switch_modo.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def _cambiar_vista(self, clase_vista, boton_seleccionado):
        """Destruye el frame actual de forma segura y conmuta la iluminación del menú."""
        if hasattr(self, "vista_actual") and self.vista_actual:
            self.vista_actual.destroy() 
            
        # Actualizamos el feedback visual del menú lateral
        for boton in self._botones_menu:
            if boton == boton_seleccionado:
                boton.configure(fg_color=Theme.BG_MAIN) # Color de enfoque activo
            else:
                boton.configure(fg_color="transparent") # Apagamos el resto
                
        # Instanciamos la nueva interfaz correspondiente
        self.vista_actual = clase_vista(self.area_trabajo)
        self.vista_actual.pack(fill="both", expand=True)


if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    app = MainWindow()
    app.mainloop()