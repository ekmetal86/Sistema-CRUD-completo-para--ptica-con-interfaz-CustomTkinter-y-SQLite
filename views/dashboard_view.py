import customtkinter as ctk
from views.theme import Theme
from models.database import obtener_conexion, calcular_stock_remanente

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self._construir_ui()

    def _construir_ui(self):
        lbl_titulo = ctk.CTkLabel(self, text="Panel de Control (Dashboard)", font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN)
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        total_modelos, total_unidades, total_movimientos = self._obtener_metricas()

        frame_cards = ctk.CTkFrame(self, fg_color="transparent")
        frame_cards.pack(fill="x", pady=10)
        frame_cards.grid_columnconfigure((0, 1, 2), weight=1)

        self._crear_card(frame_cards, 0, "👓 Modelos Activos", str(total_modelos), Theme.ACCENT)
        self._crear_card(frame_cards, 1, "📦 Stock Físico Total", str(total_unidades), Theme.SUCCESS)
        self._crear_card(frame_cards, 2, "📜 Historial Movimientos", str(total_movimientos), Theme.WARNING)

    def _crear_card(self, parent, col, titulo, valor, color_borde):
        card = ctk.CTkFrame(parent, fg_color=Theme.BG_CARD, corner_radius=12, border_width=2, border_color=color_borde)
        card.grid(row=0, column=col, padx=10, pady=10, sticky="nsew")

        lbl_t = ctk.CTkLabel(card, text=titulo, font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED)
        lbl_t.pack(anchor="w", padx=20, pady=(15, 5))

        lbl_v = ctk.CTkLabel(card, text=valor, font=("Segoe UI", 28, "bold"), text_color=Theme.TEXT_MAIN)
        lbl_v.pack(anchor="w", padx=20, pady=(0, 15))

    def _obtener_metricas(self):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # 1. Total modelos activos
        cursor.execute("SELECT id_anteojo FROM anteojos WHERE activo = 1")
        ids = [row[0] for row in cursor.fetchall()]
        total_modelos = len(ids)

        # 2. Total unidades físicas remanentes
        total_unidades = sum(calcular_stock_remanente(cursor, id_p) for id_p in ids)

        # 3. Total registros en auditoría
        cursor.execute("SELECT COUNT(*) FROM movimientos")
        total_movimientos = cursor.fetchone()[0]

        conexion.close()
        return total_modelos, total_unidades, total_movimientos