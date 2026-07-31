import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
from views.theme import Theme
from controllers.ventas_controller import obtener_productos_disponibles, registrar_venta_producto

class VentasView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self.productos_map = {}
        
        self._construir_ui()
        self.recargar_productos()

    def _construir_ui(self):
        # 1. Título principal usando PACK
        lbl_titulo = ctk.CTkLabel(
            self, text="Registrar Venta de Producto", 
            font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN
        )
        lbl_titulo.pack(anchor="w", pady=(0, 15))

        # 2. Contenedor Card usando PACK
        card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        card.pack(fill="both", expand=True, padx=10, pady=10)

        # Configuración de columnas DENTRO de card (acá sí usamos GRID sin mezclar)
        card.grid_columnconfigure(0, weight=3)
        card.grid_columnconfigure(1, weight=2)

        # --- COLUMNA IZQUIERDA: FORMULARIO ---
        frame_form = ctk.CTkFrame(card, fg_color="transparent")
        frame_form.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        lbl_prod = ctk.CTkLabel(frame_form, text="Seleccionar Anteojo:", font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED)
        lbl_prod.pack(anchor="w", pady=(0, 5))

        self.combo_productos = ctk.CTkComboBox(
            frame_form, font=Theme.fuente_normal, dropdown_font=Theme.fuente_normal,
            fg_color=Theme.BG_INPUT, text_color=Theme.TEXT_MAIN, 
            border_color=Theme.BG_SIDEBAR, height=38, command=self._al_seleccionar_producto
        )
        self.combo_productos.pack(fill="x", pady=(0, 15))

        lbl_cant = ctk.CTkLabel(frame_form, text="Cantidad a Vender:", font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED)
        lbl_cant.pack(anchor="w", pady=(0, 5))

        self.entry_cantidad = ctk.CTkEntry(
            frame_form, font=Theme.fuente_normal, fg_color=Theme.BG_INPUT, 
            text_color=Theme.TEXT_MAIN, border_color=Theme.BG_SIDEBAR, height=38
        )
        self.entry_cantidad.pack(fill="x", pady=(0, 20))
        self.entry_cantidad.insert(0, "1")

        btn_venta = ctk.CTkButton(
            frame_form, text="🏷️ Confirmar y Registrar Venta", 
            font=Theme.fuente_subtitulo, fg_color=Theme.SUCCESS, 
            hover_color="#27AE60", text_color="#FFFFFF", height=45,
            command=self._procesar_venta
        )
        btn_venta.pack(fill="x", pady=(10, 0))

        # --- COLUMNA DERECHA: PREVISUALIZACIÓN DE FOTO ---
        frame_preview_container = ctk.CTkFrame(card, fg_color="transparent")
        frame_preview_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        lbl_preview_title = ctk.CTkLabel(
            frame_preview_container, text="Vista Previa del Producto:", 
            font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED
        )
        lbl_preview_title.pack(anchor="w", pady=(0, 5))

        self.frame_preview = ctk.CTkFrame(frame_preview_container, fg_color=Theme.BG_SIDEBAR, corner_radius=8)
        self.frame_preview.pack(fill="both", expand=True)

        self.lbl_imagen = ctk.CTkLabel(self.frame_preview, text="Sin vista previa", font=Theme.fuente_normal, text_color=Theme.TEXT_MUTED)
        self.lbl_imagen.pack(expand=True, fill="both", padx=10, pady=10)

    def recargar_productos(self):
        productos = obtener_productos_disponibles()
        self.productos_map.clear()
        opciones = []

        for p in productos:
            id_a, marca, modelo, color, stock, foto = p
            label_texto = f"{marca} {modelo} ({color}) — Stock disponible: {stock}"
            self.productos_map[label_texto] = {"id": id_a, "stock": stock, "foto": foto}
            opciones.append(label_texto)

        if opciones:
            self.combo_productos.configure(values=opciones)
            self.combo_productos.set(opciones[0])
            self._al_seleccionar_producto(opciones[0])
        else:
            self.combo_productos.configure(values=["Sin productos con stock"])
            self.combo_productos.set("Sin productos con stock")
            self._limpiar_imagen()

    def _al_seleccionar_producto(self, seleccion):
        if seleccion not in self.productos_map:
            self._limpiar_imagen()
            return

        ruta_foto = self.productos_map[seleccion]["foto"]
        if ruta_foto and os.path.exists(ruta_foto):
            try:
                img_pil = Image.open(ruta_foto)
                img_ctk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(200, 160))
                self.lbl_imagen.configure(image=img_ctk, text="")
            except Exception:
                self._limpiar_imagen()
        else:
            self._limpiar_imagen()

    def _limpiar_imagen(self):
        self.lbl_imagen.configure(image=None, text="🖼️ Sin Foto Disponible")

    def _procesar_venta(self):
        seleccion = self.combo_productos.get()
        if seleccion not in self.productos_map:
            messagebox.showerror("Error", "Seleccioná un producto válido.")
            return

        info = self.productos_map[seleccion]
        cant_str = self.entry_cantidad.get()

        exito, msg = registrar_venta_producto(info["id"], cant_str)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.entry_cantidad.delete(0, "end")
            self.entry_cantidad.insert(0, "1")
            self.recargar_productos()
        else:
            messagebox.showerror("Error", msg)