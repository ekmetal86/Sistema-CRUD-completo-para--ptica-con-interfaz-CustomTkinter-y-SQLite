import customtkinter as ctk
from views.theme import Theme
from views.modal_detalle_marca import ModalDetalleMarca
from controllers.dashboard_controller import obtener_resumen_stock_por_marca

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self._construir_ui()

    def _construir_ui(self):
        lbl_titulo = ctk.CTkLabel(
            self, text="Panel de Control (Dashboard)", 
            font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN
        )
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        self.frame_cards = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.frame_cards.pack(fill="both", expand=True)

        self.cargar_tarjetas_marcas()

    def cargar_tarjetas_marcas(self):
        for widget in self.frame_cards.winfo_children():
            widget.destroy()

        resumen = obtener_resumen_stock_por_marca()

        if not resumen:
            lbl_vacio = ctk.CTkLabel(
                self.frame_cards, text="No hay marcas ni productos registrados.",
                font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED
            )
            lbl_vacio.pack(pady=40)
            return

        col_max = 3
        for index, item in enumerate(resumen):
            row = index // col_max
            col = index % col_max

            card = ctk.CTkButton(
                self.frame_cards,
                text=f"🏷️ {item['marca']}\n\nStock Total: {item['stock_total']}",
                font=Theme.fuente_subtitulo,
                fg_color=Theme.BG_CARD,
                hover_color=Theme.BG_SIDEBAR,
                border_width=1,
                border_color=Theme.ACCENT,
                text_color=Theme.TEXT_MAIN,
                height=120,
                corner_radius=12,
                command=lambda id_m=item['id_marca'], nom_m=item['marca']: self._abrir_modal_marca(id_m, nom_m)
            )
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            self.frame_cards.grid_columnconfigure(col, weight=1)

    def _abrir_modal_marca(self, id_marca, nombre_marca):
        ModalDetalleMarca(self, id_marca, nombre_marca)