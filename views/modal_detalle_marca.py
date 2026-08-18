import customtkinter as ctk
from views.theme import Theme
from controllers.dashboard_controller import obtener_modelos_por_marca

class ModalDetalleMarca(ctk.CTkToplevel):
    def __init__(self, parent, id_marca, nombre_marca):
        super().__init__(parent)
        self.title(f"Stock - {nombre_marca}")
        self.geometry("600x450")
        self.configure(fg_color=Theme.BG_MAIN)
        self.transient(parent)
        self.grab_set()

        lbl_titulo = ctk.CTkLabel(
            self, text=f"Marca: {nombre_marca}", 
            font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN
        )
        lbl_titulo.pack(anchor="w", padx=20, pady=(20, 10))

        scroll_container = ctk.CTkScrollableFrame(self, fg_color=Theme.BG_CARD, corner_radius=10)
        scroll_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        modelos = obtener_modelos_por_marca(id_marca)

        if not modelos:
            lbl_vacio = ctk.CTkLabel(
                scroll_container, text="Sin modelos disponibles con stock para esta marca.",
                font=Theme.fuente_normal, text_color=Theme.TEXT_MUTED
            )
            lbl_vacio.pack(pady=30)
            return

        frame_header = ctk.CTkFrame(scroll_container, fg_color="transparent")
        frame_header.pack(fill="x", pady=(5, 10))
        frame_header.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(frame_header, text="Modelo", font=Theme.fuente_subtitulo, text_color=Theme.ACCENT).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(frame_header, text="Color", font=Theme.fuente_subtitulo, text_color=Theme.ACCENT).grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(frame_header, text="Forma", font=Theme.fuente_subtitulo, text_color=Theme.ACCENT).grid(row=0, column=2, sticky="w")
        ctk.CTkLabel(frame_header, text="Stock", font=Theme.fuente_subtitulo, text_color=Theme.ACCENT).grid(row=0, column=3, sticky="e")

        for item in modelos:
            row = ctk.CTkFrame(scroll_container, fg_color=Theme.BG_SIDEBAR, corner_radius=6)
            row.pack(fill="x", pady=4, padx=2)
            row.grid_columnconfigure((0, 1, 2, 3), weight=1)

            ctk.CTkLabel(row, text=item["modelo"], font=Theme.fuente_normal, text_color=Theme.TEXT_MAIN).grid(row=0, column=0, sticky="w", padx=8, pady=6)
            ctk.CTkLabel(row, text=item["color"], font=Theme.fuente_normal, text_color=Theme.TEXT_MAIN).grid(row=0, column=1, sticky="w", padx=8, pady=6)
            ctk.CTkLabel(row, text=item["forma"], font=Theme.fuente_normal, text_color=Theme.TEXT_MUTED).grid(row=0, column=2, sticky="w", padx=8, pady=6)
            ctk.CTkLabel(row, text=str(item["stock"]), font=Theme.fuente_subtitulo, text_color=Theme.ACCENT).grid(row=0, column=3, sticky="e", padx=8, pady=6)