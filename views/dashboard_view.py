import customtkinter as ctk
from views.theme import Theme
# Importamos las funciones financieras de tu controlador
from controllers.inventario_controller import obtener_resumen_inventario, obtener_valoracion_total

class DashboardView(ctk.CTkFrame):
    def __init__(self, master):
        # Heredamos de CTkFrame y lo hacemos transparente para que tome el fondo de la app
        super().__init__(master, fg_color="transparent")
        
        # 1. TÍTULO DEL MÓDULO
        self.lbl_titulo = ctk.CTkLabel(
            self, 
            text="Dashboard General", 
            font=Theme.fuente_titulo(), 
            text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 25))
        
        # 2. CONTENEDOR PARA LAS TARJETAS (Métricas)
        # Usamos una grilla interna para que las tarjetas se dividan el espacio 50/50
        self.contenedor_cards = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_cards.pack(fill="x", anchor="n")
        self.contenedor_cards.grid_columnconfigure((0, 1), weight=1)
        
        # 3. CÁLCULO DE DATOS EN TIEMPO REAL
        # Consumimos la información que viene de la Base de Datos a través del Controlador
        datos_inventario = obtener_resumen_inventario()
        total_unidades = sum(item['stock'] for item in datos_inventario)
        valor_capital = obtener_valoracion_total()
        
        # 4. TARJETA A: STOCK TOTAL
        self.card_stock = ctk.CTkFrame(self.contenedor_cards, fg_color=Theme.BG_CARD, corner_radius=12)
        self.card_stock.grid(row=0, column=0, padx=(0, 12), sticky="nsew")
        
        lbl_stock_tit = ctk.CTkLabel(
            self.card_stock, text="UNIDADES EN ESTANTERÍA", 
            font=Theme.fuente_subtitulo(), text_color=Theme.TEXT_MUTED
        )
        lbl_stock_tit.pack(pady=(15, 2), padx=20, anchor="w")
        
        lbl_stock_num = ctk.CTkLabel(
            self.card_stock, text=f"{total_unidades} u.", 
            font=Theme.fuente_titulo(), text_color=Theme.ACCENT
        )
        lbl_stock_num.pack(pady=(0, 15), padx=20, anchor="w")
        
        # 5. TARJETA B: CAPITAL INVERTIDO
        self.card_capital = ctk.CTkFrame(self.contenedor_cards, fg_color=Theme.BG_CARD, corner_radius=12)
        self.card_capital.grid(row=0, column=1, padx=(12, 0), sticky="nsew")
        
        lbl_cap_tit = ctk.CTkLabel(
            self.card_capital, text="CAPITAL EN MERCADERÍA", 
            font=Theme.fuente_subtitulo(), text_color=Theme.TEXT_MUTED
        )
        lbl_cap_tit.pack(pady=(15, 2), padx=20, anchor="w")
        
        lbl_cap_num = ctk.CTkLabel(
            self.card_capital, text=f"${valor_capital:,.2f}", 
            font=Theme.fuente_titulo(), text_color=Theme.ACCENT
        )
        lbl_cap_num.pack(pady=(0, 15), padx=20, anchor="w")