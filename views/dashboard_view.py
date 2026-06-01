import customtkinter as ctk
from views.theme import Theme
# Importamos la nueva función analítica
from controllers.inventario_controller import obtener_metricas_dashboard

class DashboardView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # Pedimos las métricas reales a la base de datos
        metricas = obtener_metricas_dashboard()
        
        # TÍTULO
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Panel de Control (Dashboard)", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 25))
        
        # CONTENEDOR DE TARJETAS (Grid horizontal)
        self.contenedor_tarjetas = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_tarjetas.pack(fill="x")
        
        # TARJETA 1: Variedad de Modelos
        self.crear_tarjeta(
            self.contenedor_tarjetas, "Modelos Registrados", 
            str(metricas["total_modelos"]), "👓"
        ).pack(side="left", padx=(0, 20), expand=True, fill="both")
        
        # TARJETA 2: Stock Neto Total
        self.crear_tarjeta(
            self.contenedor_tarjetas, "Unidades en Depósito", 
            f"{metricas['total_unidades']} u.", "📦"
        ).pack(side="left", padx=(0, 20), expand=True, fill="both")
        
        # TARJETA 3: Marcas Diferentes (Nueva métrica analítica)
        self.crear_tarjeta(
            self.contenedor_tarjetas, "Marcas en Catálogo", 
            str(metricas["total_marcas"]), "🏷️"
        ).pack(side="left", expand=True, fill="both")

    def crear_tarjeta(self, master, titulo, valor, icono):
        """Método de diseño para renderizar las tarjetas estadísticas."""
        tarjeta = ctk.CTkFrame(master, fg_color="#1E293B", corner_radius=10, height=120)
        
        lbl_icono = ctk.CTkLabel(tarjeta, text=icono, font=("Arial", 28))
        lbl_icono.pack(pady=(15, 0))
        
        lbl_titulo = ctk.CTkLabel(tarjeta, text=titulo, font=Theme.fuente_normal(), text_color="#94A3B8")
        lbl_titulo.pack()
        
        lbl_valor = ctk.CTkLabel(tarjeta, text=valor, font=Theme.fuente_subtitulo(), text_color=Theme.ACCENT)
        lbl_valor.pack(pady=(0, 15))
        
        return tarjeta